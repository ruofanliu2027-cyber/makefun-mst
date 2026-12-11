[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ruofanliu2027-cyber/makefun-mst/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ruofanliu2027-cyber/makefun-mst/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

# Minimum Spanning Tree Blitz solver

`main.py` reads the single `.in` file from the input directory
(`/input`, or `$MAKEFUN_INPUT_DIR` when set) and writes the total weight
of a minimum spanning tree — or `-1` when the graph is disconnected —
to the matching `.out` file in the output directory (`/output`, or
`$MAKEFUN_OUTPUT_DIR`). Python 3.13, standard library only.

## How it works

Kruskal's algorithm with union-find (path halving, union by size),
tuned for speed in pure Python:

- The input is plain decimal integers separated by spaces and newlines,
  so swapping the separators for commas turns it into a JSON array that
  the standard library's C scanner (`_json`) parses far faster than
  `map(int, data.split())`; a `map(int, ...)` fallback covers builds
  without `_json`. Weights stay exact Python integers throughout.
- Each edge is packed into a single integer
  (`weight << 32 | u << 16 | v`), so sorting the edges is a plain
  integer sort with no tuple comparisons.
- When a sample of the weights shows only a few distinct values, edges
  are bucketed by weight instead of sorted, and the buckets are
  processed in ascending order — the same Kruskal order without the
  sort.
- The union-find loop skips edges whose endpoints already share a
  parent pointer, and stops as soon as `n - 1` edges are taken.
- After the answer file is written and closed, the process exits via
  `os._exit(0)`, skipping interpreter teardown that would otherwise
  spend milliseconds freeing the parse's hundreds of thousands of
  integers.
