[![Bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/slur-hunter/undervisited-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/slur-hunter/undervisited-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

A small offline forecaster for the [make.fun bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4): given a snapshot of Roblox games (under 25,000 visits), it ranks the 10 most likely to pass 100,000 visits within 30 days.

`main.py` (Python 3.13, no dependencies) reads the snapshot from `$MAKEFUN_INPUT_DIR/<id>.in` and writes `{"ranked": [...]}` to `$MAKEFUN_OUTPUT_DIR/<id>.out`. It is a logistic regression fitted on the 12 public practice snapshots: sustained rate (median of the last 5 active days), log-linear growth trend, favorites and session length as staying-power signals, and a large negative weight on volatility — one-day spikes fade, smooth trajectories break out. A platform log-slope gate outputs an empty list on flat weeks, which is the only passing answer when nothing breaks out.

Verified with the kit's official checker on all 13 public examples: ex1 and the 3 viral and 3 no-breakout practice snapshots pass (bar 0.4); the 6 quiet/normal snapshots score 0.07–0.38. Deterministic: two runs produce byte-identical output.
