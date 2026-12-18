# futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ravendummy002/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ravendummy002/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure-stdlib Python. Each cell carries a bitmask
domain of candidate values; a queue-driven propagator eliminates singleton
values from row/column peers and prunes inequality neighbours by their
current min/max bounds, hidden-single scans over every row and column unit
assign forced values, and MRV backtracking (smallest domain first, degree
tie-break) finishes whatever propagation leaves open. Mask tables
(popcount, value lists, min/max, bound masks) are precomputed once, and
per-size peer/unit structures are cached across the batch, so a full batch
of 32 grids up to 8x8 solves well inside the time limit including
interpreter startup.

## Run it

Locally, feed a batch on stdin and read the solved grids on stdout:

```sh
python3 main.py < sample.txt
```

Input format: `T` puzzles; each puzzle is `N K`, then `N` lines of givens
(`0` for empty), then `K` lines `r1 c1 r2 c2` meaning
`grid[r1][c1] < grid[r2][c2]`. Output is `N` space-separated lines per
puzzle, no blank lines between puzzles.

In grading, the program reads the batch from `/input/<id>.in` and writes
the solved grids to `/output/<id>.out`.

<sub>Entered on [make.fun](https://make.fun/?ref=r16q3s2q&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
