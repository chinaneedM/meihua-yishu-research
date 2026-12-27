"""B954 research-only reconstruction. No calendar conversion or prediction."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path

BRANCH = range(1, 13)
AUDIT = Path(__file__).resolve().parents[1] / "docs/KEIO-YEAR-INPUT-AND-HOUR-SEPARATION-B954.json"


def r(value, modulus):
    return (value - 1) % modulus + 1


def cast(s, y, h):
    upper_sum = s + y
    total = upper_sum + h
    return r(upper_sum, 8), r(total, 8), r(total, 6)


def by_subtraction(s, y, h):
    def remove_groups(x, n):
        while x > n:
            x -= n
        return x
    return tuple(remove_groups(x, n) for x, n in
                 [(s+y, 8), (s+y+h, 8), (s+y+h, 6)])


def models(s, year, person, h):
    base = cast(s, year, h)
    switched = cast(s, person, h)
    return {"calendar": base, "person": switched,
            "sum_control": cast(s, year + person, h),
            "upper_only_control": (switched[0], *base[1:])}


def single_domain(s):
    pairs = list(product(BRANCH, repeat=2))
    groups = defaultdict(list)
    for y, h in pairs:
        f = cast(s, y, h)
        assert f == by_subtraction(s, y, h)
        groups[f].append((y, h))
    collisions = []
    for a, b in combinations(pairs, 2):
        dy, dh = b[0]-a[0], b[1]-a[1]
        same = cast(s, *a) == cast(s, *b)
        assert same == (dy % 8 == 0 and (dy+dh) % 24 == 0)
        if same:
            assert (dy, dh) == (8, -8)
            collisions.append([list(a), list(b)])
    assert len(collisions) == 16
    assert Counter(map(len, groups.values())) == {1: 112, 2: 16}
    assert len({f[1:] for f in groups}) == 23
    masks = Counter()
    distances = Counter()
    ties = Counter()
    for y, p, h in product(BRANCH, repeat=3):
        m = models(s, y, p, h)
        a, b = m["calendar"], m["person"]
        if y == p:
            assert a == b
            continue
        assert a != b
        mask = "".join(t for i, t in enumerate("ULM") if a[i] != b[i])
        masks[mask] += 1
        distances[len(set(m.values()))] += 1
        for k, v in combinations(m, 2):
            if m[k] == m[v]:
                ties[k + "=" + v] += 1
        for candidate in {r(h-1, 12), r(h+1, 12)}:
            assert cast(s, y, h) != cast(s, p, candidate)
    assert sum(masks.values()) == 1584
    return {"same_triples": collisions,
            "distinct_triples": len(groups), "distinct_without_upper": 23,
            "year_only_changed_components": dict(masks),
            "n_distinct_model_outputs_for_unequal_years":
                {str(k): v for k, v in sorted(distances.items())},
            "equal_model_pairs_for_unequal_years": dict(ties)}


def calculate():
    reference = single_domain(1)
    for s in range(2, 25):
        assert single_domain(s) == reference
    # For fixed month and day, losing the upper trigram hides a change of origin.
    assert cast(19, 6, 4) == (1, 5, 5)
    assert cast(19, 5, 4) == (8, 4, 4)
    assert cast(19, 6, 3) == (1, 4, 4)
    assert cast(19, 2, 11) == cast(19, 10, 3) == (5, 8, 2)
    probe = models(19, 6, 5, 4)
    assert len(set(probe.values())) == 4
    # Holding the clock fixed does not identify which term supplied a unit.
    assert cast(19, 5, 4) == cast(18, 6, 4)
    return {"definition": "r_n in 1..n; U upper, L lower, M moving line",
            "sum_residue_classes_checked": 24, "year_hour_pairs_per_sum": 144,
            "unordered_distinct_pair_checks_per_sum": 10296,
            "model_inputs_per_sum": 1728, "unequal_year_inputs_per_sum": 1584,
            **reference,
            "probe_s19_y6_p5_h4": {k: list(v) for k, v in probe.items()},
            "historical_arithmetic_s19_y6_h4": list(cast(19, 6, 4))}


if __name__ == "__main__":
    result = calculate()
    if AUDIT.exists():
        assert result == json.loads(AUDIT.read_text(encoding="utf-8"))["calculation"]
    print(json.dumps(result, ensure_ascii=False, indent=2))
