from math import comb, isclose

import pytest

from experiment import BALLOT, problem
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


@pytest.mark.parametrize("kind", KINDS)
def test_path_moves_one_open_cell_at_a_time(kind):
    for name in MAPS:
        for seed in range(40):
            grid = MAPS[name](15, seed)
            path = hybrid(grid, kind)[1]
            assert not any(grid[y][x] for x, y in path)
            assert all(max(abs(a - x), abs(b - y)) == 1
                       for (x, y), (a, b) in zip(path, path[1:]))


def test_no_path():
    grid = [[False] * 3, [True] * 3, [False] * 3]
    cost, path, _, _ = hybrid(grid, "motzkin")
    assert cost == float("inf") and path == []


def test_motzkin_rule_counts_motzkin_numbers():
    def count(state, neighbours, goal):
        if state[:2] == (goal, goal):
            return 1
        return sum(count(t, neighbours, goal) for t in neighbours(state))

    found = []
    for n in range(1, 8):
        start, neighbours, _ = problem(MAPS["open"](n, 0), "motzkin")
        found.append(count(start, neighbours, n - 1))
    assert found == [1, 1, 2, 4, 9, 21, 51]


@pytest.mark.parametrize("name", ["catalan", *BALLOT])
def test_ballot_rule_counts_match_reflection_principle(name):
    def count(state, neighbours, goal):
        if state[:2] == (goal, goal):
            return 1
        return sum(count(t, neighbours, goal) for t in neighbours(state))

    w = BALLOT.get(name, 0)
    for n in range(1, 12):
        start, neighbours, _ = problem(MAPS["open"](n, 0), name)
        m = n - 1
        expected = comb(2 * m, m) - (comb(2 * m, m + w + 1) if m + w + 1 <= 2 * m else 0)
        assert count(start, neighbours, m) == expected
