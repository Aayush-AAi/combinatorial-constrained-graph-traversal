"""A* on grid maps, with optional Motzkin / Schroder path restrictions.

A grid is a list of rows; grid[y][x] is True for a wall.
Start is (0, 0) and the goal is (n-1, n-1).
"""
from heapq import heappush, heappop
from math import inf, isclose, sqrt

ROOT2 = sqrt(2)
RIGHT_UP = [(1, 0, 1), (0, 1, 1)]
FOUR_WAY = RIGHT_UP + [(-1, 0, 1), (0, -1, 1)]
DIAGONALS = [(1, 1, ROOT2), (1, -1, ROOT2), (-1, 1, ROOT2), (-1, -1, ROOT2)]
EIGHT_WAY = FOUR_WAY + DIAGONALS


def octile(x, y, goal):
    dx, dy = abs(goal - x), abs(goal - y)
    return max(dx, dy) + (ROOT2 - 1) * min(dx, dy)


# name -> (normal moves, restricted moves, heuristic)
DIAGONAL = [(1, 1, ROOT2)]
# Motzkin up / down / flat steps drawn as two right, two up, or one diagonal.
# Schroder: single right, up or diagonal steps. Both stay on or below the diagonal.
KINDS = {
    "motzkin": (EIGHT_WAY, [(2, 0, 2), (0, 2, 2)] + DIAGONAL, octile),
    "schroder": (EIGHT_WAY, RIGHT_UP + DIAGONAL, octile),
}


def astar(grid, moves, h, below_diagonal=False):
    """Return (cost, path, expanded). cost is inf and path is [] if unreachable."""
    n = len(grid)
    goal, start = n - 1, (0, 0)
    if grid[0][0] or grid[goal][goal]:
        return inf, [], 0
    best, parent, closed = {start: 0}, {start: None}, set()
    h0 = h(0, 0, goal)
    queue = [(h0, h0, start)]  # (f, h, cell): ties go to the cell nearer the goal
    while queue:
        _, _, cell = heappop(queue)
        if cell in closed:
            continue
        closed.add(cell)
        x, y = cell
        if x == goal and y == goal:
            path = []
            while cell is not None:
                path.append(cell)
                before = parent[cell]
                if before and 2 in (cell[0] - before[0], cell[1] - before[1]):
                    path.append(((cell[0] + before[0]) // 2, (cell[1] + before[1]) // 2))
                cell = before
            return best[(x, y)], path[::-1], len(closed)
        for dx, dy, step in moves:
            a, b = x + dx, y + dy
            if not (0 <= a < n and 0 <= b < n) or grid[b][a]:
                continue
            # a two-cell step also needs the cell it passes through to be open
            if 2 in (dx, dy) and grid[y + dy // 2][x + dx // 2]:
                continue
            if below_diagonal and b > a:
                continue
            cost = best[cell] + step
            if cost < best.get((a, b), inf) - 1e-9:
                best[(a, b)], parent[(a, b)] = cost, cell
                rest = h(a, b, goal)
                heappush(queue, (round(cost + rest, 9), rest, (a, b)))
    return inf, [], len(closed)


def normal(grid, kind):
    moves, _, h = KINDS[kind]
    return astar(grid, moves, h)


def hybrid(grid, kind):
    """Try the restricted search; accept only a provably shortest path.

    Returns (cost, path, expanded, used_fallback).
    """
    _, restricted, h = KINDS[kind]
    cost, path, expanded = astar(grid, restricted, h, below_diagonal=True)
    # h(start) is a lower bound on any path, so matching it proves optimality.
    if isclose(cost, h(0, 0, len(grid) - 1), abs_tol=1e-6):
        return cost, path, expanded, False
    cost, path, more = normal(grid, kind)
    return cost, path, expanded + more, True
