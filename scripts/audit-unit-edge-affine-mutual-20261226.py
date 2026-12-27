"""Research-only exact finite checks. The dimension theorem also needs its analytic proof."""
from collections import Counter
from itertools import combinations, product
import json

V = ((7, 24), (15, 20), (20, 15), (20, -15), (15, -20), (7, -24))
X = tuple(product((0, 1), repeat=6))
EDGE2 = 2500


def point(x):
    return tuple(sum((2 * b - 1) * v[j] for b, v in zip(x, V)) for j in (0, 1))


def distance2(a, b):
    return sum((i - j) ** 2 for i, j in zip(a, b))


def hamming(x, y):
    return sum(a != b for a, b in zip(x, y))


def mutual(x):
    return (x[1], x[2], x[3], x[2], x[3], x[4])


def cycle(mid):
    return [(a, *mid, d) for a, d in ((0, 0), (0, 1), (1, 1), (1, 0))]


def check_fiber(c, domain):
    assert len(set(c)) == 4 and set(c) <= domain
    assert len({mutual(x) for x in c}) == 1
    assert all(hamming(x, y) == 1 for x, y in zip(c, c[1:] + c[:1]))


def audit():
    P = {x: point(x) for x in X}
    assert len(set(P.values())) == 64
    assert all(sum(a * a for a in v) == 625 for v in V)
    for x in X:
        a, b = P[x]
        assert P[tuple(1 - s for s in x)] == (-a, -b)
        assert P[x[::-1]] == (a, -b)
    hist, shorter = Counter(), Counter()
    pairs = 0
    minimum = None
    for x, y in combinations(X, 2):
        k, q = hamming(x, y), distance2(P[x], P[y])
        assert q > 0 and (q == EDGE2) == (k == 1)
        hist[k] += 1
        if k > 1 and q < EDGE2:
            shorter[k] += 1
        pairs += 1
        minimum = q if minimum is None else min(minimum, q)
    assert pairs == 2016 and hist[1] == 192
    assert sum(shorter.values()) == 433 and minimum == 64
    # Separate signed-difference check, without enumerating vertex pairs.
    deltas = 0
    for z in product((-1, 0, 1), repeat=6):
        k = sum(a != 0 for a in z)
        q = sum(sum(a * v[j] for a, v in zip(z, V)) ** 2 for j in (0, 1))
        assert (q == 0) == (k == 0)
        assert (q == 625) == (k == 1)
        deltas += 1
    assert deltas == 729
    Y = {mutual(x) for x in X}
    Z = {mutual(y) for y in Y}
    assert len(Y) == 16 and len(Z) == 4
    zero, one, odd, even = (0,) * 6, (1,) * 6, (1, 0) * 3, (0, 1) * 3
    assert Z == {zero, one, odd, even}
    assert [mutual(s) for s in (zero, one, odd, even)] == [zero, one, even, odd]
    for mid in product((0, 1), repeat=4):
        check_fiber(cycle(mid), set(X))
    for b, c in product((0, 1), repeat=2):
        check_fiber(cycle((b, c, b, c)), Y)
    # The standard 6-coordinate embedding gives the attainable upper bound.
    for x, y in combinations(X, 2):
        assert distance2(x, y) == hamming(x, y)
    return {
        "vectors": V,
        "vertices": len(P),
        "unordered_pairs_checked": pairs,
        "signed_differences_checked": deltas,
        "edge_length": 50,
        "pairs_by_hamming_distance": dict(sorted(hist.items())),
        "nonedges_shorter_than_edge_by_hamming": dict(sorted(shorter.items())),
        "nonedges_shorter_than_edge": sum(shorter.values()),
        "min_squared_pair_distance": minimum,
        "complement_and_reversal_checks": 2 * len(P),
        "full_mutual_fiber_squares": 16,
        "mutual_image_fiber_squares": 4,
        "mutual_image_counts": [64, len(Y), len(Z)],
        "stable_points": ["".join(map(str, x)) for x in (zero, one, odd, even)],
        "stable_action": ["".join(map(str, mutual(x))) for x in (zero, one, odd, even)],
        "standard_embedding_pairs_checked": pairs,
        "scope": "FINITE_COMBINATORIAL_PREMISES_AND_EXPLICIT_CONSTRUCTIONS_ONLY",
        "result": "PASS",
    }


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, separators=(",", ":")))
