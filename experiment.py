"""Every algorithm x every path structure. Every move costs 1, so BFS is valid.

Structures (on or below the diagonal, y <= x, except ballot):
  catalan  : right and up (Dyck paths)
  motzkin  : right-right, up-up, diagonal (the two halves of a pair are separate moves)
  schroder : right, up, diagonal
  ballot_w : right and up, at most w cells above the diagonal (y <= x + w)
"""
from collections import deque
from heapq import heappush, heappop
from math import inf
from time import perf_counter

from maps import MAPS

R, U, D = (1, 0), (0, 1), (1, 1)
FOUR = [R, U, (-1, 0), (0, -1)]
EIGHT = FOUR + [D, (1, -1), (-1, 1), (-1, -1)]
BALLOT = {"ballot_2": 2, "ballot_4": 4, "ballot_8": 8}  # name -> w
STRUCTURES = ["catalan", "motzkin", "schroder", *BALLOT]
WITH_DIAGONALS = ("motzkin", "schroder")  # compared with the 8-way search


def problem(grid, structure):
    """Return (start, neighbours, heuristic). structure None/'eight' = unrestricted."""
    n = len(grid)
    goal = n - 1
    slack = BALLOT.get(structure, 0)
    moves = {None: FOUR, "eight": EIGHT, "motzkin": [R, U, D], "schroder": [R, U, D]}.get(structure, [R, U])
    restricted = structure not in (None, "eight")

    def neighbours(state):
        x, y, last = state
        # in motzkin, `last` holds a half-finished pair that must be completed
        pending = last if structure == "motzkin" else None
        for dx, dy in [pending] if pending else moves:
            a, b = x + dx, y + dy
            if not (0 <= a < n and 0 <= b < n) or grid[b][a] or (restricted and b > a + slack):
                continue
            if structure == "motzkin":
                half = (dx, dy) if pending is None and (dx, dy) != D else None
                yield (a, b, half)
            else:
                yield (a, b, None)

    if structure == "eight" or structure in WITH_DIAGONALS:
        def h(s):
            return max(goal - s[0], goal - s[1])
    else:
        def h(s):
            return abs(goal - s[0]) + abs(goal - s[1])
    return (0, 0, None), neighbours, h


def bfs(start, neighbours, h, goal):
    dist, queue, work = {start: 0}, deque([start]), 0
    while queue:
        s = queue.popleft()
        work += 1
        if s[:2] == goal:
            return dist[s], work
        for t in neighbours(s):
            if t not in dist:
                dist[t] = dist[s] + 1
                queue.append(t)
    return inf, work


def best_first(start, neighbours, h, goal):
    dist, queue, closed, tick = {start: 0}, [(h(start), h(start), 0, start)], set(), 0
    while queue:
        s = heappop(queue)[3]
        if s in closed:
            continue
        closed.add(s)
        if s[:2] == goal:
            return dist[s], len(closed)
        for t in neighbours(s):
            if dist[s] + 1 < dist.get(t, inf):
                dist[t] = dist[s] + 1
                tick += 1
                rest = h(t)
                heappush(queue, (dist[t] + rest, rest, tick, t))
    return inf, len(closed)


def dijkstra(start, neighbours, h, goal):
    return best_first(start, neighbours, lambda s: 0, goal)


def bellman_ford(start, neighbours, h, goal):
    dist, order, work, changed = {start: 0}, [start], 0, True
    while changed:
        changed = False
        for s in order:  # order grows while we scan it
            work += 1
            for t in neighbours(s):
                if dist[s] + 1 < dist.get(t, inf):
                    if t not in dist:
                        order.append(t)
                    dist[t] = dist[s] + 1
                    changed = True
    return min((d for s, d in dist.items() if s[:2] == goal), default=inf), work


ALGORITHMS = {"bfs": bfs, "dijkstra": dijkstra, "astar": best_first,
              "bellman_ford": bellman_ford}


def solve(grid, algorithm, structure):
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return inf, 0
    start, neighbours, h = problem(grid, structure)
    return ALGORITHMS[algorithm](start, neighbours, h, (n - 1, n - 1))


def brute_force(grid, structure):
    """Try every simple path. Only for tiny grids."""
    start, neighbours, _ = problem(grid, structure)
    goal, best, seen = len(grid) - 1, [inf], {(0, 0)}

    def walk(s, length):
        if s[:2] == (goal, goal):
            best[0] = min(best[0], length)
            return
        for t in neighbours(s):
            if t[:2] not in seen and length + 1 < best[0]:
                seen.add(t[:2])
                walk(t, length + 1)
                seen.remove(t[:2])

    walk(start, 0)
    return best[0]


def verify():
    checks = 0
    for make in MAPS.values():
        for seed in range(25):
            grid = make(5, seed)
            for structure in [None, "eight"] + STRUCTURES:
                truth = brute_force(grid, structure)
                for algorithm in ALGORITHMS:
                    got = solve(grid, algorithm, structure)[0]
                    assert got == truth, (seed, structure, algorithm, got, truth)
                    checks += 1
    print("brute-force checks passed:", checks)


def main():
    verify()
    totals = {}
    for name, make in MAPS.items():
        for n in (15, 31, 63):
            for seed in range(20):
                grid = make(n, seed)
                for algorithm in ALGORITHMS:
                    base = {}
                    for key in (None, "eight"):
                        t = perf_counter()
                        base[key] = (*solve(grid, algorithm, key), perf_counter() - t)
                    for structure in STRUCTURES:
                        t = perf_counter()
                        cost, work = solve(grid, algorithm, structure)
                        spent = perf_counter() - t
                        truth, base_work, base_time = base["eight" if structure in WITH_DIAGONALS else None]
                        # without the true answer, accept only a cost equal to the lower bound
                        start, _, h = problem(grid, structure)
                        if cost != h(start):
                            work += base_work
                            spent += base_time
                        row = totals.setdefault((name, structure, algorithm), [0] * 6)
                        solvable = truth < inf  # a map with no path cannot be "kept"
                        for i, value in enumerate((solvable and cost == truth, solvable, work, base_work, spent, base_time)):
                            row[i] += value
    print("map,structure,algorithm,solvable_maps,shortest_kept_pct,work_ratio_with_fallback,time_ratio_with_fallback")
    for (name, structure, algorithm), (kept, count, w, bw, t, bt) in totals.items():
        print(name, structure, algorithm, count, round(100 * kept / count),
              round(w / bw, 2), round(t / bt, 2), sep=",")


if __name__ == "__main__":
    main()
