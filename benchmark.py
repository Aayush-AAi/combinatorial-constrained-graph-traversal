"""Compare normal A* with the hybrid. Writes results.csv."""
import csv
from time import perf_counter

from maps import MAPS
from search import KINDS, hybrid, normal

SIZES = [31, 63, 127]
SEEDS = range(30)


def timed(function, *args):
    start = perf_counter()
    result = function(*args)
    return result, (perf_counter() - start) * 1000


def main():
    rows = []
    for kind in KINDS:
        for name, make in MAPS.items():
            for n in SIZES:
                base_nodes = hybrid_nodes = base_ms = hybrid_ms = fallbacks = 0
                for seed in SEEDS:
                    grid = make(n, seed)
                    (cost, _, seen), ms = timed(normal, grid, kind)
                    (h_cost, _, h_seen, fell_back), h_ms = timed(hybrid, grid, kind)
                    assert cost == h_cost or abs(cost - h_cost) < 1e-6
                    base_nodes += seen
                    hybrid_nodes += h_seen
                    base_ms += ms
                    hybrid_ms += h_ms
                    fallbacks += fell_back
                count = len(SEEDS)
                rows.append({
                    "kind": kind, "map": name, "size": n,
                    "normal_nodes": round(base_nodes / count),
                    "hybrid_nodes": round(hybrid_nodes / count),
                    "normal_ms": round(base_ms / count, 2),
                    "hybrid_ms": round(hybrid_ms / count, 2),
                    "fallback_pct": round(100 * fallbacks / count),
                })
    with open("results.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(*row.values(), sep="\t")


if __name__ == "__main__":
    main()
