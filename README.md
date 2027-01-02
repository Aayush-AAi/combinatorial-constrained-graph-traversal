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
- **25% walls and mazes:** fallback on 80-100% of maps, so the restricted search is mostly wasted work.

## Second experiment: 4 algorithms x 4 structures

BFS, Dijkstra, A* and Bellman-Ford with Catalan, Motzkin, Schroder and Narayana rules.
Every move costs 1, including diagonals, so these numbers are not comparable with the first experiment.
Catalan means Dyck paths (right and up). Motzkin moves are two cells long, so each half counts as one move.
Narayana allows at most (n-1)//2 peaks.

| Map | Shortest path kept (Catalan) | BFS time ratio with fallback |
|---|---|---|
| Open | 100% | about 0.3 |
| 10% walls | 83% | 0.44 |
| 25% walls | 60% | 0.89 |
| Maze | 0% | 1.01 |

- The algorithm does not change which shortest paths are kept; the structure does.
- Schroder kept fewer (72% and 37% with walls), and Motzkin fewest (22% and 10%). Narayana was much slower on all maps except mazes.
- The brute-force check uses 5x5 maps and shares the movement rules with the algorithms,
  so it checks the searching, not the rules themselves.

## Limitations

- Timings are a single run per map and only a few milliseconds, so treat them as rough.
- Only corner-to-corner paths on square grids.
- Diagonal moves may pass between two walls that touch at a corner.
- This is an experiment with established ideas, not a new algorithm.

## Next steps

- Repeat timings and plot them
- Add a side-by-side visualiser of explored cells
- Try weighted grids, where the certificate is harder to satisfy
