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
python experiment.py > experiment_results.csv   # all 24 combinations
python lines.py       # slopes and shifts of the line, writes lines_results.csv
python backtrack.py   # k backward moves, writes backtrack_results.csv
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

## Third experiment: changing the constraint line

BFS with right and up moves, on cells with `y <= m*x + w`, falling back to normal BFS.

- **Equation manipulation (w):** shifts the line upward.
- **Vector manipulation (m):** rotates the line's direction vector (1, m) about the start.

`m = 1, w = 0` is the Catalan rule. Each map type uses 60 maps, run on two sets of seeds.

Shortest paths found among solvable maps / work compared with normal BFS, on 25% walls:

| Setting | Seeds 0-19 (36 solvable) | Seeds 100-119 (47 solvable) |
|---|---|---|
| m=1, w=0 | 12 / 0.95 | 15 / 0.89 |
| Rotate only, m=2 | 23 / 0.85 | 28 / 0.78 |
| Shift only, w=2 | 22 / 0.90 | 35 / 0.66 |
| Both, m=2, w=2 | 30 / 0.79 | 40 / 0.66 |
| Shift only, w=4 | 27 / 0.83 | 39 / 0.59 |
| Both, m=2, w=4 | 31 / 0.79 | 44 / 0.58 |

- **25% walls:** combining the two found more paths than either alone, for the same work or less.
- **10% walls:** `w = 2` alone found all 58 paths in both sets; rotating as well only added work.

## Fourth experiment: backward moves

Right/up paths under `y <= x`, allowing at most k left or down moves (`backtrack.py`).

| Map | k = 0 | k = 2 or more |
|---|---|---|
| 10% walls (58 solvable) | 48 | 48 |
| 25% walls (36 solvable) | 12 | 13 |
| Maze (60 solvable) | 0 | 0 |

Backward moves added work and found almost nothing new: the diagonal line is the tighter limit.

## Limitations

- Timings are a single run per map and only a few milliseconds, so treat them as rough.
- Only corner-to-corner paths on square grids.
- Diagonal moves may pass between two walls that touch at a corner.
- This is an experiment with established ideas, not a new algorithm.

## Next steps

- Repeat timings and plot them
- Add a side-by-side visualiser of explored cells
- Try weighted grids, where the certificate is harder to satisfy
