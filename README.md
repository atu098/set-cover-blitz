[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/atu098/set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/atu098/set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard)

# Set Cover Blitz

Exact minimum set cover for batches of instances, in `main.py`
(Python 3, standard library only). Each universe of at most 40 elements
is one integer bitmask. Empty, duplicate and dominated subsets are
dropped, elements are renumbered rarest-first, and a greedy cover gives
an upper bound. From a lower bound (largest-subset counting and a
packing of elements no two of which share a subset) upward, a
depth-first decision search asks whether d subsets can cover what
remains, branching on the rarest uncovered element — every cover must
choose one of the few subsets containing it — with the same bounds
pruning each node and failed masks memoized. The first d that works is
the exact minimum; an element in no subset answers -1. Reads the batch
from `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes one answer per
line to `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`).
