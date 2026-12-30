"""Seeded test maps. grid[y][x] is True for a wall."""
import random


def open_map(n, seed=0):
    return [[False] * n for _ in range(n)]


def random_walls(n, seed=0, density=0.2):
    rng = random.Random(seed)
    grid = [[rng.random() < density for _ in range(n)] for _ in range(n)]
    grid[0][0] = grid[n - 1][n - 1] = False
    return grid


def maze(n, seed=0):
    """Depth-first maze. n must be odd so that both corners are open."""
    if n % 2 == 0:
        raise ValueError("maze size must be odd")
    rng = random.Random(seed)
    grid = [[True] * n for _ in range(n)]
    grid[0][0] = False
    stack = [(0, 0)]
    while stack:
        x, y = stack[-1]
        options = [(dx, dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                   if 0 <= x + dx < n and 0 <= y + dy < n and grid[y + dy][x + dx]]
        if not options:
            stack.pop()
            continue
        dx, dy = rng.choice(options)
        grid[y + dy // 2][x + dx // 2] = False
        grid[y + dy][x + dx] = False
        stack.append((x + dx, y + dy))
    return grid


MAPS = {
    "open": open_map,
    "walls_10": lambda n, s: random_walls(n, s, 0.10),
    "walls_25": lambda n, s: random_walls(n, s, 0.25),
    "maze": maze,
}
