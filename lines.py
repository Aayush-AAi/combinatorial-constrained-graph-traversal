"""Right/up paths under the line y <= m*x + w, with fallback to normal BFS.

m turns the line and w shifts it. m=1, w=0 is the Catalan rule.
Maps with no path at all are not counted as found. Writes lines_results.csv.
"""
import csv
from collections import deque
from math import inf
from time import perf_counter

from experiment import solve
from maps import MAPS

SLOPES = [1, 1.5, 2, 4]
SHIFTS = [0, 2, 4, 8]


def bounded_bfs(grid, m, w):
    """Return (cost, expanded) using only right and up moves."""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return inf, 0
    seen, queue, work = {(0, 0)}, deque([(0, 0, 0)]), 0
    while queue:
        x, y, dist = queue.popleft()
        work += 1
        if x == y == n - 1:
            return dist, work
        for a, b in ((x + 1, y), (x, y + 1)):
            if a < n and b < n and b <= m * a + w and not grid[b][a] and (a, b) not in seen:
                seen.add((a, b))
                queue.append((a, b, dist + 1))
    return inf, work


def main():
    rows = [["map", "first_seed", "m", "w", "found", "solvable",
             "work_ratio", "time_ratio"]]
    for name, make in MAPS.items():
        for first in (0, 100):
            grids = [make(n, seed) for n in (15, 31, 63)
                     for seed in range(first, first + 20)]
            base = []
            for grid in grids:
                t = perf_counter()
                base.append((*solve(grid, "bfs", None), perf_counter() - t))
            for m in SLOPES:
                for w in SHIFTS:
                    found = work = base_work = 0
                    spent = base_time = 0.0
                    for grid, (truth, w0, t0) in zip(grids, base):
                        t = perf_counter()
                        cost, count = bounded_bfs(grid, m, w)
                        elapsed = perf_counter() - t
                        # a right/up path that reaches the goal is always shortest
                        if cost < inf:
                            assert cost == truth
                            found += 1
                        else:
                            count, elapsed = count + w0, elapsed + t0
                        work += count
                        spent += elapsed
                        base_work += w0
                        base_time += t0
                    rows.append([name, first, m, w, found,
                                 sum(truth < inf for truth, _, _ in base),
                                 round(work / base_work, 2),
                                 round(spent / base_time, 2)])
    with open("lines_results.csv", "w", newline="") as file:
        csv.writer(file).writerows(rows)
    print("wrote lines_results.csv with", len(rows) - 1, "rows")


if __name__ == "__main__":
    main()
