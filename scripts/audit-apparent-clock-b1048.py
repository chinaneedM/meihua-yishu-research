"""Audit the clock comparison offline with exact rational units and finite sets."""
from collections import Counter
from datetime import date, datetime, timezone
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path
import json

DOCS = Path(__file__).resolve().parents[1] / "docs"


def read(name):
    return json.loads((DOCS / name).read_bytes(), parse_float=F)


def count_designs(samples, ids, size, require_constant=False):
    """Count covers of policy pairs. Types with the same mask are interchangeable."""
    pairs = list(combinations(ids, 2))
    classes = Counter()
    for row in samples.values():
        if require_constant and any(len(row[i]) > 1 for i in ids):
            continue
        mask = sum(1 << j for j, (a, b) in enumerate(pairs) if row[a].isdisjoint(row[b]))
        if mask:
            classes[mask] += 1
    # At the minimum size, a duplicate mask would be a redundant observation.
    full = (1 << len(pairs)) - 1
    total = 0
    for choice in combinations(classes, size):
        covered = 0
        for mask in choice:
            covered |= mask
        if covered == full:
            total += prod(classes[mask] for mask in choice)
    return total


def main():
    a = read("APPARENT-CLOCK-B1048.json")
    old = read("CLOCK-SAMPLING-B1047.json")
    s = a["scenario"]
    naoj, iers = (a["observations"][k] for k in ("naoj", "iers"))
    reg = {v["id"]: v["url"] for v in read("SOURCE-REGISTRY-R1.json")["sources"]
           if v["id"] in ("MH-S-0087", "MH-S-2659")}
    checks = 0

    def check(condition, msg):
        nonlocal checks
        if not condition:
            raise ValueError(msg)
        checks += 1

    check(reg == {u["id"]: u["url"] for u in (naoj, iers)}, "source identity")
    check(naoj["at"] == "UT1 00:00" and iers["at"] == "UTC 00:00", "time scales")
    check(naoj["physical_pages"] == [2, 18] and
          naoj["seconds"] == [F("-392.6"), F("-393.6")], "EOT sign")
    for i, (label, mjd, value, sigma) in enumerate(iers["rows"]):
        check(label == naoj["dates"][i] and mjd == 60880 + i
              and (date.fromisoformat(label) - date(1858, 11, 17)).days == mjd, label)
        check((value, sigma) == [(F("60.0546"), F("0.0262")),
                                  (F("60.6568"), F("0.0298"))][i], "IERS milliseconds")
    origin = datetime.fromisoformat(s["origin"]).astimezone(timezone.utc)
    check(origin.isoformat() == "2025-07-24T15:00:00+00:00", "civil origin")
    check(a["charts"] == old["charts"] and a["positions"] == old["positions"] and
          len({(u, m) for u, l, m in a["charts"]}) == 4, "observable states")
    keys = [tuple(p[:3]) for p in a["policies"]]
    check(len(keys) == 18 and set(keys) == set(product("CMV", "CMV", (0, 23))), "policy set")
    lon = (s["longitude_east"] - 120) * 240
    check(lon == -1200 and s["branch_start"] == 23, "baseline")
    d0, d1 = (row[2] / 1000 for row in iers["rows"])
    e0, e1 = naoj["seconds"]

    def offsets(t):
        utc = origin.hour * 3600 + t
        d = d0 + (d1 - d0) * utc / 86400
        ut1 = utc + d
        if not 0 <= utc < 86400 or not 0 <= ut1 < 86400:
            raise ValueError("interpolation outside adjacent points")
        return d, e0 + (e1 - e0) * ut1 / 86400

    def output(t, d, e):
        clock = {"C": t, "M": t + lon + d, "V": t + lon + d + e}
        if min(clock.values()) < -7200 or max(clock.values()) >= 7200:
            raise ValueError("hour outside Hai and Zi")
        return [int(clock[h] >= 0) + 2 * int(clock[g] >= (3600 if cut == 0 else 0))
                for h, g, cut in keys]

    def possible(t, radius):
        # For these intervals at most one of the six transitions is uncertain.
        rows = [output(t + dt, d, e) for dt, d, e in
                product((-radius, radius), s["d_interval"], s["e_interval"])]
        return tuple(frozenset(column) for column in zip(*rows))

    check([s["d_interval"], s["e_interval"], s["observation_interval"]]
          == [[-1, 1], [-395, -391], [-120, 120]], "stress parameters")
    lo, hi = s["minute_range_inclusive"]
    check((lo, hi) == (-10, 89), "100-minute scope")
    exact, stress = {}, {}
    for m in range(lo, hi + 1):
        t = 60 * m
        d, e = offsets(t)
        check(0 < d < 1 and -395 < e < -391, "nominal corrections")
        exact[m] = tuple(frozenset([x]) for x in output(t, d, e))
        stress[m] = possible(t, 120)
        check(all(x <= y for x, y in zip(exact[m], stress[m])) and
              max(map(len, stress[m])) <= 2, "nominal and extrema")
    for j, policy in enumerate(a["policies"]):
        check([next(iter(exact[m][j])) for m in a["probe_minutes"]] == policy[3], policy[:3])
    for probe, (_, x, y, left, right) in zip(a["probe_minutes"], a["zones"], strict=True):
        check([m for m in exact if exact[m] == exact[probe]] == list(range(x, y + 1)), "zone")
        check([m for m in stress if stress[m] == exact[probe]] == list(range(left, right + 1)),
              "stable zone")
    for spec in a["counts"]:
        ids = [j for j, (h, g, cut) in enumerate(keys) if h == g or spec["mode"] == "independent"]
        n = spec["minimum"]
        check(len(ids) == spec["policies"], "policy count")
        check(all(count_designs(exact, ids, k) == 0 for k in range(1, n)), "no smaller set")
        check(count_designs(exact, ids, n) == spec["designs"], "nominal")
        check(count_designs(stress, ids, n) == spec["distinguishable"], "disjoint outputs")
        check(count_designs(stress, ids, n, True) == spec["stable"], "all stable")
    # To distinguish the two 23h solar policies need M >= 0 while V < 0.
    # Enumerate the bottleneck in seconds; test attainability in all five gaps.
    for step, label in [(60, "minute"), (1, "second")]:
        best = max(min(t - 1201, 1589 - t) for t in range(1200, 1591, step))
        check(best == a["precision"]["max_integer_radius_s_at_" + label], "best radius")
        edge = 1380 if step == 60 else 1395
        times = (600, edge, 2400, 4200, 3600 + edge)
        options = {t: possible(t, best) for t in times}
        check(count_designs(options, range(18), 5, True) == 1, "simultaneous attainment")
        check(any(len(v) > 1 for v in possible(edge, best + 1)), "edge failure")
    print(f"B1048 {checks} checks, 18 policies, nominal, disjoint and stable designs")
    if checks != a["verification"]["checks"]:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
