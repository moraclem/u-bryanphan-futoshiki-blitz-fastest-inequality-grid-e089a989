# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/moraclem/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/moraclem/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python 3.13 (standard library only, no
dependencies), built for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

Each run reads a batch of puzzles (grid size 4–8, givens, and inequality clues
between cells) from the single file in the input directory and writes every
solved grid to the output directory, in input order. When no input directory is
present it reads standard input and writes standard output instead, for local
checks.

## Approach

- Every cell keeps its possible values as a bitmask.
- A work queue drives propagation: a settled value leaves its row and column,
  and each inequality pushes bounds through still-empty cells — the smaller
  cell is trimmed below the larger cell's maximum, the larger cell above the
  smaller cell's minimum — so chains of inequalities prune before any guessing.
- Rows and columns are scanned for hidden singles (a value that fits in only
  one cell of the unit) whenever a domain in them shrinks.
- Search branches on the cell with the fewest remaining candidates (MRV);
  ties go to the cell constraining the most still-unsolved peers and
  inequality neighbours, copying the small mask list per guess. On locally
  generated minimal-clue 8×8 batches this dynamic tie-break cut solving
  time by roughly a quarter against plain first-cell MRV.
- Peer and unit tables are cached per grid size across the batch, input is
  parsed in bulk from bytes, and output is assembled as bytes.
