from math import isclose

import pytest

from maps import MAPS
from search import KINDS, astar, hybrid


def zero(x, y, goal):
    return 0


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", MAPS)
def test_hybrid_matches_dijkstra(kind, name):
    for seed in range(40):
        grid = MAPS[name](15, seed)
        expected = astar(grid, KINDS[kind][0], zero)[0]
        cost = hybrid(grid, kind)[0]
        assert cost == expected or isclose(cost, expected)


@pytest.mark.parametrize("kind", KINDS)
def test_open_map_needs_no_fallback(kind):
    _, path, _, fell_back = hybrid(MAPS["open"](10, 0), kind)
    assert not fell_back
    assert path[0] == (0, 0) and path[-1] == (9, 9)
    assert all(y <= x for x, y in path)


def test_no_path():
    grid = [[False, True], [True, False]]
    cost, path, _, _ = hybrid(grid, "dyck")
    assert cost == float("inf") and path == []
