"""Independent four-equation check. Each tuple is in Qian, Dui, Li, Zhen, Xun, Kan, Gen, Kun order."""
from itertools import combinations, permutations
from pathlib import Path
import json


def witness(pool):
    solutions = []
    full = []
    dropped = [[] for _ in range(4)]
    for t in permutations(pool):
        q, d, l, z, x, k, g, u = t
        differences = (q+x-6, g+l-10, u+k-14, l+d-5)
        failed = [i for i, n in enumerate(differences) if n % 6]
        if not failed:
            solutions.append(t)
            if not any(differences):
                full.append(t)
            for rows in dropped:
                rows.append(t)
        if len(failed) == 1:
            dropped[failed[0]].append(t)
    return solutions, full, dropped


def minima(rows, target_only):
    for n in range(9):
        hits = []
        for keys in combinations(range(8), n):
            projections = [tuple(row[k] for k in keys) for row in rows]
            if target_only:
                good = projections.count(tuple(k+1 for k in keys)) == 1
            else:
                good = len(set(projections)) == len(rows)
            if good:
                hits.append("".join("乾兑离震巽坎艮坤"[k] for k in keys))
        if hits:
            return hits


def check():
    a, b, d = witness(range(1, 9))
    f, g, m = witness((1, 2, 3, 4, 6, 7, 8, 9))
    assert not f and not g and len(a) == 32 and len(b) == 4
    assert [len(v) for v in d] == [156, 192, 192, 128]
    assert [len(v) for v in m] == [240, 128, 120, 160]
    return dict(ordinal=[len(v) for v in d], palace=[len(v) for v in m],
                counterexamples=[list(v[0]) for v in m], match=minima(a, True),
                identify=minima(a, False), exact=minima(b, False))


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs" / "FOUR-INDEPENDENT-SUMS-B1420.json"
    assert check() == json.loads(path.read_text(encoding="utf-8"))["data"]["results"]
    print("PASS B1420: two number pools and all minimal projections")
