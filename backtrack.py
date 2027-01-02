"""Catalan paths (on or below the diagonal) with at most k left/down moves.

Run from the repo folder:  python backtrack.py
k = None means no limit, which is the best the diagonal limit can ever do.
"""
import csv
from collections import deque
from itertools import count
from math import inf
from time import perf_counter

from experiment import solve
from maps import MAPS

FORWARD = [(1, 0), (0, 1)]
BACKWARD = [(-1, 0), (0, -1)]


def bfs_k(grid, k):
    """Return (cost, expanded). A cell is revisited only with fewer backward moves."""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return inf, 0
    limit = inf if k is None else k
    fewest = {(0, 0): 0}
    queue, work = deque([(0, 0, 0, 0)]), 0
    while queue:
        x, y, used, dist = queue.popleft()
        work += 1
        if x == y == n - 1:
            return dist, work
        for moves, price in ((FORWARD, 0), (BACKWARD, 1)):
            total = used + price
            if total > limit:
                continue
            for dx, dy in moves:
                a, b = x + dx, y + dy
                if not (0 <= a < n and 0 <= b <= a) or grid[b][a]:
                    continue
                if total < fewest.get((a, b), inf):
                    fewest[a, b] = total
                    queue.append((a, b, total, dist + 1))
    return inf, work


def brute(grid, k):
    n, best = len(grid), [inf]

    def walk(x, y, used, length, seen):
        if x == y == n - 1:
            best[0] = min(best[0], length)
            return
        for dx, dy in FORWARD + BACKWARD:
            a, b, total = x + dx, y + dy, used + (dx + dy < 0)
            if (0 <= b <= a < n and not grid[b][a] and (a, b) not in seen
                    and (k is None or total <= k) and length + 1 < best[0]):
                walk(a, b, total, length + 1, seen | {(a, b)})

    walk(0, 0, 0, 0, {(0, 0)})
    return best[0]


def main():
    for make, seed, k in ((m, s, k) for m in MAPS.values() for s in range(25)
                          for k in (0, 2, 4, None)):
        grid = make(5, seed)
        assert bfs_k(grid, k)[0] == brute(grid, k), (seed, k)
    print("brute-force checks passed")
    rows = [["map", "k", "found", "solvable", "work_ratio", "time_ratio"]]
    for name, make in MAPS.items():
        grids = [make(n, seed) for n in (15, 31, 63) for seed in range(20)]
        base = []
        for grid in grids:
            t = perf_counter()
            base.append((*solve(grid, "bfs", None), perf_counter() - t))
        for k in (0, 2, 4, 8, 16, None):
            kept = work = base_work = 0
            spent = base_time = 0.0
            for grid, (truth, w0, t0) in zip(grids, base):
                t = perf_counter()
                cost, w = bfs_k(grid, k)
                dt = perf_counter() - t
                kept += truth < inf and cost == truth
                # accept only a cost equal to the lower bound, else run normal BFS
                if cost != 2 * (len(grid) - 1):
                    w, dt = w + w0, dt + t0
                work += w
                spent += dt
                base_work += w0
                base_time += t0
            rows.append([name, "no limit" if k is None else k, kept,
                         sum(truth < inf for truth, _, _ in base),
                         round(work / base_work, 2), round(spent / base_time, 2)])
    with open("backtrack_results.csv", "w", newline="") as file:
        csv.writer(file).writerows(rows)
    for row in rows:
        print(*row, sep="\t")


if __name__ == "__main__":
    main()
