"""Exact enumeration for five recorded cases. No narrative outcomes are inputs."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import ceil, floor
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
SCALES = (Fraction(1, 2), Fraction(1), Fraction(2))
HOURS = "子丑寅卯辰巳午未申酉戌亥"


def read(name):
    return json.loads((DOCS / name).read_bytes())


def moving(total):
    return (total - 1) % 6 + 1


def groups(units, rounding="exact", observed="both"):
    """Keep the given pair fixed by including its case index in every group key."""
    apply = {"exact": Fraction, "floor": floor, "ceil": ceil}[rounding]
    result = defaultdict(list)
    for (key, base), h, scale in product(units, range(1, 13), SCALES):
        total = base + h
        days = apply(scale * total)
        line = moving(total)
        obs = {"both": (line, days), "days": (days,), "line": (line,)}[observed]
        result[(key, *obs)].append((h, scale))
    return dict(result)


def summary(g):
    counts = Counter(map(len, g.values()))
    return {"inputs": sum(k * v for k, v in counts.items()), "groups": len(g),
            "multiplicities": {str(k): v for k, v in sorted(counts.items())}}


def collisions(g):
    return [{"case": case, "moving": line, "days": str(days),
             "inputs": [[h, str(scale)] for h, scale in candidates]}
            for (case, line, days), candidates in g.items() if len(candidates) > 1]


def main():
    d = read("HOUR-AND-DEADLINE-B1044.json")
    b960 = {p["key"]: p for p in read("CASTING-EXAMPLES-AND-BOUNDARY-EVIDENCE-B960.json")["paths"]}
    b971 = {row[0]: row for row in read("HOUR-INPUT-DUE-DATE-AND-KETTLE-B971.json")["rows"]}
    b1043 = {(r["case"], r["witness"]): r for r in read("RESPONSE-WINDOWS-B1043.json")["readings"]}
    tests = []

    def test(name, condition):
        if not condition or name in tests:
            raise ValueError(name)
        tests.append(name)

    cases = d["fixed_inputs"]
    units = [(k, sum(r["parts"][:2])) for k, r in cases.items()]
    test("coverage", dict(units) == {"old": 6, "boy": 10, "ox": 14, "chicken": 6, "branch": 5})
    base = dict(units)
    exact = groups(units)
    days_only = groups(units, observed="days")
    for key, r in cases.items():
        upper, lower, hour = r["parts"]
        line, n = r["line"], r["forecast_numeral"]
        total = sum(r["parts"])
        test(key + "_b960", b960[key]["parts"] == r["parts"] and line == b960[key]["line_check"])
        source = b971[r["name"]]
        test(key + "_b971", source[2:8] == [upper, lower, HOURS[hour - 1], line, hour, total])
        test(key + "_line", [h for h in range(1, 13) if moving(base[key] + h) == line] == source[8])
        test(key + "_joint", exact[(key, line, n)] == [(hour, Fraction(r["ratio"]))])
        test(key + "_days_alone", days_only[(key, n)] == exact[(key, line, n)])
        test(key + "_neighbors", all(moving(base[key] + ((hour - 1 + delta) % 12) + 1) != line
                                    for delta in (-1, 1)))
    test("ox_words", [b1043["ox", w]["limit"] for w in "NQKW"] == [21, 21, 20, 21])
    test("ox_20_only", days_only[("ox", 20)] == [(6, 1)] and moving(14 + 6) == 2)
    test("ox_20_no_joint", ("ox", 3, 20) not in exact)
    test("ox_20_no_rounding_fix", all(("ox", 3, 20) not in groups(units, m) for m in ("floor", "ceil")))
    test("ox_line_candidates", {v for k, l, v in exact if k == "ox" and l == 3} ==
         {Fraction(15, 2), Fraction(21, 2), 15, 21, 30, 42})
    test("same_total_different_deadline", [(sum(cases[k]["parts"]), cases[k]["line"],
         cases[k]["forecast_numeral"]) for k in ("old", "chicken", "branch")] ==
         [(10, 4, 5), (10, 4, 10), (10, 4, 10)])
    test("two_observed_walk_contexts", cases["old"]["trigger_motion"] ==
         cases["branch"]["trigger_motion"] == "walking" and cases["old"]["ratio"] != cases["branch"]["ratio"])
    for name, data in (("line", groups(units, observed="line")), ("days", days_only), ("exact", exact),
                       ("floor", groups(units, "floor")), ("ceil", groups(units, "ceil"))):
        test("counts_" + name, summary(data) == d["five_case_counts"][name])
    test("two_collisions", collisions(exact) == d["exact_collisions"])
    test("ceil_additions", {c["case"] for c in collisions(groups(units, "ceil")) if c["days"] == "7"}
         == {"old", "chicken", "branch"})
    # The 64 ordered pairs are a formal control, not 64 more historical cases.
    grid = [((u, v), u + v) for u, v in product(range(1, 9), repeat=2)]
    for mode in ("exact", "floor", "ceil"):
        g = groups(grid, mode)
        test("grid_" + mode, summary(g) == d["ordered_pair_counts"][mode])
        totals = {sum(key[0]) + items[0][0] for key, items in g.items() if len(items) > 1}
        test("colliding_totals_" + mode, totals == {"exact": {6}, "floor": {5, 6}, "ceil": {6, 7}}[mode])
    test("collision_formula", all(h2 - h1 == 6 and sum(pair) + h1 == 6 and f1 == 2 * f2
         for (pair, _, _), items in groups(grid).items() if len(items) > 1
         for (h1, f1), (h2, f2) in [items]))
    test("midnight_wrap", all((moving(b + 1) - moving(b + 12)) % 6 == 1 and (b + 1) - (b + 12) == -11
                               for _, b in grid))
    test("other_encoding", [i + 1 for i, x in enumerate([9, 8, 7, 6, 5, 4] * 2) if x == 7] == [3, 9])
    test("scope", d["ledger"]["new_predictive_validation"] == 0 and d["next"].startswith("B1045"))
    test("count", len(tests) + 1 == d["verification"]["checks"])
    print(json.dumps({"status": "PASS", "passed": len(tests), "five_cases": summary(exact),
                      "formal_control": summary(groups(grid))}))


if __name__ == "__main__":
    main()
