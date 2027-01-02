from collections import deque

from experiment import problem
from maps import MAPS

grid = MAPS["walls_10"](8, 1)          # size 8, seed 1: change these


def bfs_path(structure):
    start, neighbours, _ = problem(grid, structure)
    goal = (len(grid) - 1, len(grid) - 1)
    parent, queue, explored = {start: None}, deque([start]), 0
    while queue:
        state = queue.popleft()
        explored += 1
        if state[:2] == goal:
            path = []
            while state is not None:
                path.append(state[:2])
                state = parent[state]
            return path, explored
        for nxt in neighbours(state):
            if nxt not in parent:
                parent[nxt] = state
                queue.append(nxt)
    return [], explored


# None = normal (4 directions), "eight" = normal with diagonals (compare with motzkin and schroder)
for structure in (None, "catalan", "narayana", "eight", "motzkin", "schroder"):
    path, explored = bfs_path(structure)
    length = len(path) - 1 if path else "no path"
    print(f"\n{structure or 'normal'} | length: {length} | explored: {explored}")
    for y in reversed(range(len(grid))):
        print(" ".join("#" if grid[y][x] else "*" if (x, y) in path else "."
                       for x in range(len(grid))))
