"""Undervisited Radar: rank the Roblox games most likely to pass 100k visits.

Reads one snapshot from $MAKEFUN_INPUT_DIR/<id>.in, writes a ranked shortlist
of at most 10 eligible game ids (<25,000 visits) to $MAKEFUN_OUTPUT_DIR/<id>.out.

Model: logistic regression fitted on the 12 public practice snapshots.
Features per game (standardised with MU/SD, weighted by W):
  ls5    log1p of the median of the last 5 active days (sustained rate)
  slope  log-linear trend of daily visits over the active window
  lg     log1p of growth: median last-5 / median of earlier days
  fav    favorites / visits, capped (staying power)
  sess   avg session minutes / 10, capped (staying power)
  ldays  log1p(days since release)
  vol    coefficient of variation of the active window, capped (spikiness)
  ps     platform log-slope of total daily visits (week heat)
  steady slope for games older than 14 days (steady climbers)
A large negative weight on vol is the spike trap: one-day spikes fade, smooth
trajectories break out. A game released <14 days ago has 0 for pre-release days;
only its active window is used.

Week gate: when the platform log-slope is below PS_CUT the whole platform is
flat, which on the practice data means a no-breakout week, so the answer is
an empty list (an empty list is the only passing answer then, and any pick
scores 0). Otherwise the top 10 by model score are listed.
"""
import json, math, os, statistics

W = {'ls5': 2.061, 'slope': 0.568, 'lg': 1.039, 'fav': 0.808, 'sess': 0.121,
     'ldays': 0.155, 'vol': -2.695, 'ps': 0.998, 'steady': 0.555}
MU = {'ls5': 4.6847, 'slope': 0.016, 'lg': 0.7943, 'fav': 0.0518,
      'sess': 1.3718, 'ldays': 3.6517, 'vol': 0.3891, 'ps': 0.026,
      'steady': 0.0166}
SD = {'ls5': 1.5141, 'slope': 0.0984, 'lg': 0.3558, 'fav': 0.0277,
      'sess': 0.7252, 'ldays': 1.4809, 'vol': 0.4415, 'ps': 0.022,
      'steady': 0.0646}
B = -3.249
PS_CUT = 0.010


def slope_of(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    if not den:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def plat_slope(games):
    n = min(len(g['daily_visits']) for g in games)
    tot = [sum(g['daily_visits'][d] for g in games) for d in range(n)]
    return slope_of(list(range(n)), [math.log(v + 1) for v in tot])


def feats(g, ps):
    d = g['daily_visits']
    act = min(g['days_since_release'], len(d))
    win = d[-act:] if act else [0]
    k5 = min(5, act)
    sus5 = statistics.median(win[-k5:]) if k5 else 0
    early = statistics.median(win[:-k5]) if len(win) > k5 and k5 else \
        statistics.median(win[:1])
    growth = sus5 / max(early, 1)
    slope = slope_of(list(range(len(win))), [math.log(v + 1) for v in win])
    slope = max(min(slope, 0.5), -0.5)
    m = sum(win) / len(win)
    vol = statistics.pstdev(win) / m if m > 0 else 0.0
    fav = g['favorites'] / max(g['visits'], 1)
    return {'ls5': math.log1p(sus5),
            'slope': slope,
            'lg': math.log1p(min(growth, 8)),
            'fav': min(fav, 0.12),
            'sess': min(g['avg_session_min'], 30) / 10.0,
            'ldays': math.log1p(g['days_since_release']),
            'vol': min(vol, 3.0),
            'ps': ps,
            'steady': slope if g['days_since_release'] > 14 else 0.0}


def main():
    inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    names = sorted(n for n in os.listdir(inp) if n.endswith('.in'))
    if not names:
        return
    name = names[0]
    with open(os.path.join(inp, name)) as f:
        snap = json.load(f)
    games = snap['games']
    ps = plat_slope(games)
    if ps < PS_CUT:
        ranked = []
    else:
        scored = []
        for g in games:
            if g['visits'] >= 25000:
                continue
            f = feats(g, ps)
            z = B + sum(W[k] * (f[k] - MU[k]) / SD[k] for k in W)
            scored.append((z, g['id']))
        scored.sort(key=lambda t: (-t[0], t[1]))
        ranked = [gid for _, gid in scored[:10]]
    with open(os.path.join(out, name[:-3] + '.out'), 'w') as f:
        json.dump({'ranked': ranked}, f)


main()
