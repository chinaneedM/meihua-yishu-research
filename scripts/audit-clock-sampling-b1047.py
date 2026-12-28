"""Distinguish two clock bases by outputs, with no divination outcomes as inputs."""
from datetime import datetime, timedelta
from itertools import combinations, product
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def read(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    a = read("CLOCK-SAMPLING-B1047.json")
    old = read("DATE-AND-BRANCH-B1046.json")
    base, = [r for r in old["calendar"]["examples"] if r["civil"] == "2025-07-24"]
    origin = datetime.fromisoformat(a["probe"]["origin"]).replace(tzinfo=None)
    jumps = a["probe"]["clock_offsets_seconds"]
    checks = 0

    def check(ok, why):
        nonlocal checks
        if not ok:
            raise ValueError(why)
        checks += 1

    check(jumps == {"C": 0, "M": -1200} and
          jumps["M"] == (a["probe"]["longitude_east"] - 120) * 240, "clock difference")
    check(a["positions"] == old["grid_order"] and a["charts"] == base["grid"], "grid")
    charts = [(u, m) for u, _, m in a["charts"]]
    check(len(set(charts)) == 4, "observable output")
    keys = [(p["branch_clock"], p["date_clock"], p["day_boundary"]) for p in a["policies"]]
    check(len(keys) == 8 and set(keys) == set(product("CM", "CM", (23, 0))), "policies")

    def evaluate(stamp, key, drift=0):
        h, d, cut = key
        shifted = {"C": stamp, "M": stamp + timedelta(seconds=jumps["M"] + drift)}
        day = (shifted[d] + timedelta(hours=int(cut == 23))).date()
        hour = (shifted[h].hour + 1) % 24 // 2 + 1
        if hour not in (1, 12) or (day - origin.date()).days not in (0, 1):
            raise ValueError("outside the four-state domain")
        return 2 * (day - origin.date()).days + int(hour == 1)

    def history(minute, error=0, drift=0):
        time = origin + timedelta(minutes=minute, seconds=error)
        return tuple(evaluate(time, k, drift) for k in keys)

    p = a["probe"]
    points = p["minutes"]
    check([(origin + timedelta(minutes=t)).strftime("%Y-%m-%d %H:%M") for t in points]
          == p["labels"], "rollover")
    for i, policy in enumerate(a["policies"]):
        check(policy["positions"] == [history(t)[i] for t in points] and
              policy["same_clock"] == (keys[i][0] == keys[i][1]), i)
    lo, hi = p["minute_range_inclusive"]
    nominal = {t: history(t) for t in range(lo, hi + 1)}
    check((lo, hi, len(nominal)) == (-10, 89, 100), "grid length")
    uncertainty = a["uncertainty"]
    errors = list(product(uncertainty["observation_seconds"], uncertainty["extra_M_seconds"]))
    check(set(errors) == set(product((-120, 120), (-1, 1))), "test envelope")
    # Each local time is affine and each threshold is crossed at most once.
    stable = {t for t, obs in nominal.items()
              if all(history(t, e, drift) == obs for e, drift in errors)}
    window = {}
    for group, center in zip(a["windows"], points, strict=True):
        start, stop = group["half_open_minutes"]
        domain = set(range(start, stop))
        first, last = group["stable_integer_minutes_inclusive"]
        check({t for t, obs in nominal.items() if obs == history(center)} == domain, "window")
        check(stable & domain == set(range(first, last + 1)), "stable interval")
        window.update(dict.fromkeys(domain, group["name"]))

    for spec in a["designs"]:
        ids = [i for i, (h, d, _) in enumerate(keys) if spec["clocks"] != "same" or h == d]
        check(len(ids) == spec["policies"], "candidate count")
        # Merge identical observed columns, retaining each column's multiplicity.
        types = {tuple(charts[x[i]] for i in ids) for x in nominal.values()}
        maxima = []
        for size in range(spec["minimum"] + 1):
            maxima.append(max(len(set(zip(*selected))) if size else 1
                              for selected in combinations(types, size)))
        check(maxima == spec["max_groups_by_size"] and maxima[-1] == len(ids)
              and maxima[-2] < len(ids), "minimality")
        # A mask records exactly which candidate pairs this minute separates.
        pairs = list(combinations(ids, 2))
        masks = {t: sum(1 << i for i, (x, y) in enumerate(pairs)
                        if charts[v[x]] != charts[v[y]]) for t, v in nominal.items()}
        success = robust = 0
        patterns = set()
        for selected in combinations(nominal, spec["minimum"]):
            found = 0
            for t in selected:
                found |= masks[t]
            if found == (1 << len(pairs)) - 1:
                success += 1
                robust += stable.issuperset(selected)
                patterns.add("".join(window[t] for t in selected))
        check((success, robust, sorted(patterns)) ==
              (spec["minute_designs"], spec["stable_designs"], spec["minimal_windows"]), "counts")

    lost = a["missing_date"]
    remaining = [points[i] for i in lost["indices"]]
    check([[i, j] for i, j in combinations(range(8), 2)
           if all(history(t)[i] == history(t)[j] for t in remaining)]
          == lost["indistinguishable_policy_pairs"], "middle probe")
    case = lost["lost_day_example"]
    for when, expected in [("recorded", "correct_position"), ("incorrect", "incorrect_position")]:
        check(evaluate(datetime.fromisoformat(case[when]), ("C", "C", 0)) == case[expected], when)
    print(f"B1047 {checks} checks, 100 minutes, 4950 pairs and 161700 triples")
    if checks != a["verification"]["checks"]:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
