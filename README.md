# Path-restricted grid search

**Question:** on which grid maps does restricting A* save work without losing the shortest path?

## Method

1. Run A* restricted to cells on or below the diagonal (`y <= x`).
   - Motzkin: right-right, up-up and diagonal moves (the up, down and flat steps).
   - Schroder: right, up and diagonal moves.
2. Accept the path only if its cost equals the heuristic's lower bound from the start, which proves it is shortest.
3. Otherwise run normal A* (8-way for both).

## Run

```bash
pip install -r requirements.txt
python -m pytest
python benchmark.py   # A* only, writes results.csv
python experiment.py > experiment_results.csv   # all 16 combinations
```

## First results: A* only (30 seeded maps per row, 31 to 127 cells per side)

- **Open maps:** no fallback. Both versions expand the same number of cells; the hybrid took about 30-60% less time, probably because it tries fewer moves per cell.
- **10% walls:** Motzkin and Schroder both fell back on 90-100% of maps.
- **25% walls and mazes:** fallback on every map, so the restricted search is mostly wasted work.

## Second experiment: 4 algorithms x 6 structures

BFS, Dijkstra, A* and Bellman-Ford with Catalan, Motzkin, Schroder and ballot (w = 2, 4, 8) rules.
Every move costs 1, including diagonals, so these numbers are not comparable with the first experiment.
Catalan means Dyck paths (right and up). Motzkin moves are two cells long, so each half counts as one move.
Ballot paths are right/up paths on or below `y = x + w`; w = 0 gives Catalan.

Shortest paths kept, as a share of the maps that have any path:

| Map | Catalan | Ballot w=2 | Ballot w=4 | Ballot w=8 | Schroder | Motzkin |
|---|---|---|---|---|---|---|
| Open | 100% | 100% | 100% | 100% | 100% | 100% |
| 10% walls | 83% | 100% | 100% | 100% | 72% | 22% |
| 25% walls | 33% | 61% | 75% | 86% | 34% | 7% |
| Maze | 0% | 0% | 0% | 0% | 0% | 0% |

BFS work with fallback, compared with normal BFS (below 1 is better):

| Map | Catalan | Ballot w=2 | Ballot w=4 | Ballot w=8 |
|---|---|---|---|---|
| Open | 0.51 | 0.55 | 0.59 | 0.66 |
| 10% walls | 0.60 | 0.52 | 0.56 | 0.63 |
| 25% walls | 0.95 | 0.90 | 0.83 | 0.70 |
| Maze | 1.01 | 1.01 | 1.01 | 1.02 |

- The algorithm does not change which shortest paths are kept; the structure does.
- The best w grows with wall density: w = 2 at 10% walls, w = 8 at 25% (of the values tried).
- A* gains little: it expands at least as many cells as normal A* on every map type.
- The brute-force check uses 5x5 maps and shares the movement rules with the algorithms.
  Path-count tests check the Motzkin, Catalan and ballot rules independently.

## Limitations

- Timings are a single run per map and only a few milliseconds, so treat them as rough.
- Only corner-to-corner paths on square grids.
- Diagonal moves may pass between two walls that touch at a corner.
- This is an experiment with established ideas, not a new algorithm.

## Next steps

- Repeat timings and plot them
- Add a side-by-side visualiser of explored cells
- Try weighted grids, where the certificate is harder to satisfy
