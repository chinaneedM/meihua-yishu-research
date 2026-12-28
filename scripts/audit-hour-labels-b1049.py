"""Distinguish clock labels, interval conventions and astronomical offsets."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"


def read(n):
    path, = DOCS.glob(f"*-B{n}.json")
    return json.loads(path.read_bytes(), parse_float=Fraction)


def branch(minute, p):
    """p is the whole-minute delay after an odd hour, including wrap-around."""
    return ((minute + 60 - p) // 120) % 12 + 1


def main():
    a, past, astro = read(1049), read(966), read(1048)
    check_count = 0

    def check(ok, reason):
        nonlocal check_count
        if not ok:
            raise ValueError(reason)
        check_count += 1

    book, table, result = a["book"], a["table"], a["cross_check"]
    check([r[0] for r in book["receipts"]] == [20, 21, 46, 47, 48, 52], "six views")
    for frame, batch, digest in book["receipts"]:
        ref = past["source"] if batch == 966 else read(batch)["witnesses"]["s"]
        check(digest == ref["images"][str(frame)]["sha256"] and
              book["manifest_sha256"] == ref["manifest_sha256"], frame)
    reg = json.loads((DOCS / "SOURCE-REGISTRY-R1.json").read_bytes())
    ref, = [r for r in reg["sources"] if r["id"] == table["id"]]
    check(ref["receipt"] == table["image"] and table["frame"] == 130, "table locator")
    check(table["slots"] == "".join(x * 2 for x in BRANCHES) + "子", "25 printed slots")
    anchors = {60 * r["clock"]: r["ordinal"] for r in past["anchors"]["hour"]}
    check(anchors == {120 * i: i + 1 for i in range(12)}, "book labels")
    for method, clock, parts, h, total, out in book["examples"]:
        hour = int(clock[:2])
        check(BRANCHES[h - 1] == table["slots"][hour] and sum(parts) + h == total,
              "example hour and total")
        pair = [(sum(parts) - 1) % 8 + 1, (total - 1) % 8 + 1] if method == "calendar" else parts
        check(pair + [(total - 1) % 6 + 1] == out, "casting route")
        anchors[hour * 60] = h

    def candidates(points):
        return [p for p in range(-119, 121) if
                all(branch(m, p) == i for m, i in points.items())]

    def expand(r):
        return list(range(r[0], r[1] + 1))

    phases = candidates(anchors)
    check(candidates({m: v for m, v in anchors.items() if m % 120 == 0})
          == expand(a["model"]["even_points_only"]), "even hours alone")
    check(phases == expand(a["model"]["book_only"]) == list(range(1, 61)), "book phase")
    check(candidates({60 * i: BRANCHES.index(b) + 1 for i, b in enumerate(table["slots"])})
          == phases, "table does not identify the minute cutoff")
    check({branch(23 * 60, p) for p in phases} == {12} and branch(23 * 60, 0) == 1,
          "conditional result at 23")
    check({branch(19 * 60 + 30, p) for p in phases} == {10, 11}, "19:30")
    check([60 + p for p in phases] == past["point_test"]["candidate_first_xu"], "B966")

    # Rebuild B1048's two interpolations. Only the branch cutoff varies.
    data = astro["observations"]
    d1, d2 = [row[2] / 1000 for row in data["iers"]["rows"]]
    e1, e2 = data["naoj"]["seconds"]
    lo, hi = astro["scenario"]["minute_range_inclusive"]
    local = []
    for t in range(lo, hi + 1):
        fraction = Fraction(54000 + 60 * t, 86400)
        d = d1 + (d2 - d1) * fraction
        e = e1 + (e2 - e1) * (fraction + d / 86400)
        local.append([23 * 60 + t + v / 60 for v in (Fraction(0), d - 1200, d - 1200 + e)])
    check(result["probes"] == astro["probe_minutes"], "same design")
    signatures, first, all_three = {}, {}, []
    sizes = Counter()
    for p in phases:
        samples = set()
        for i, c in enumerate("CMV"):
            full = tuple(branch(row[i], p) for row in local)
            onset = lo + full.index(1)
            check(full == tuple(12 if m < onset else 1 for m in range(lo, hi + 1)),
                  "one switch per clock")
            check(onset == p + result["minute_grid_offsets"][i], "rounded onset")
            first[c, p] = onset
            signatures[c, p] = full
            samples.add(tuple(full[m - lo] for m in result["probes"]))
        sizes[str(len(samples))] += 1
        if len(samples) == 3:
            all_three.append(p)
    check(dict(sizes) == result["by_distinct_hour_histories"] and
          all_three == result["all_three_phases"], "phase groups")
    check(len(first) == result["phase_clock_pairs"] and
          len(set(signatures.values())) == result["distinct_first_zi_minutes"], "whole grid")
    check(dict(Counter(str(n) for n in Counter(first.values()).values())) ==
          result["multiplicities"], "multiplicity")
    examples = [tuple(x) for x in result["same_date_basis_example"]]
    check({first[x] for x in examples} == {result["shared_effective_minute"]} and
          len({signatures[x] for x in examples}) == 1, "indistinguishable histories")
    print(f"B1049 {check_count} checks, {len(phases)} phases, {len(set(first.values()))} histories")
    if check_count != a["verification"]["checks"]:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
