"""Replay adjacent calendar labels. No ephemeris or prediction engine."""
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
import json

DOCS = Path(__file__).resolve().parents[1] / "docs"


def read(n):
    p, = DOCS.glob(f"*-B{n}.json")
    return json.loads(p.read_bytes())


def chart(a, h):
    return [(a - 1) % 8 + 1, (a + h - 1) % 8 + 1, (a + h - 1) % 6 + 1]


def grid(a, b, hours=(12, 1)):
    return [chart(x, h) for x in (a, b) for h in hours]


def partitions(cells):
    return [len({tuple(c[i] for i in ix) for c in cells})
            for ix in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]]


def main():
    checks = 0

    def check(value, context):
        nonlocal checks
        if not value:
            raise ValueError(context)
        checks += 1

    audit = read(1046)
    source, result = audit["authority"], audit["calendar"]
    old = read(844)
    check((source["url"], source["source"]) ==
          (old["evidence"][3]["url"], old["evidence"][3]["id"]), "HKO")
    starts = source["month_starts_and_seed"]
    observed = [[date(2025, m, d).isoformat(), lunar] for m, d, lunar, day in starts]
    check(observed == read("048")["boundary_data"]["lunar"]
          and observed[1:] == old["model"]["lunar"], "month labels")
    check(starts[0] == [1, 1, 12, 2] and all(s[3] == 1 for s in starts[1:]), "seed")
    check(source["leap_first"] == observed[7][0] == "2025-07-25", "leap date")
    paths = [r for r in read(960)["paths"] if r["mode"] == "calendar"]
    check([r["key"] for r in paths] == ["plum", "peony"], "calendar controls")
    for row in paths:
        v, p = row["recomputed"], row["parts"]
        check(chart(sum(p[:3]), p[3]) == [v["upper"], v["lower"], v["moving"]], p)

    # Advance day labels from the transcribed month starts. January 1 is day 2.
    labels, month_starts = {}, {s: m for s, m in observed[1:]}
    year, month, day = 5, 12, 1
    for i in range(365):
        stamp = (date(2025, 1, 1) + timedelta(days=i)).isoformat()
        if stamp in month_starts:
            check(day in (29, 30), stamp)
            month, day = month_starts[stamp], 1
            if month == 1:
                year = 6
        else:
            day += 1
        labels[stamp] = [year, month, day]
    ordered = list(labels.values())
    hist = Counter()
    counts = audit["distinct_per_delta"]
    for prev, cur in zip(ordered, ordered[1:]):
        a, b = sum(prev), sum(cur)
        hist[str(b - a)] += 1
        check(partitions(grid(a, b)) == counts[str(b - a)], (prev, cur))
    check(dict(hist) == result["delta_histogram"] and
          sum(hist.values()) == result["adjacent_pairs"] == 364 and
          result["grid_count"] == 4 * sum(hist.values()), "year totals")
    for item in result["examples"]:
        d = item["civil"]
        nxt = (date.fromisoformat(d) + timedelta(days=1)).isoformat()
        x, y = labels[d], labels[nxt]
        check((x, y, grid(sum(x), sum(y))) ==
              (item["before"], item["after"], item["grid"]), d)

    years = [[n, step, (1 + 1 + step) - (12 + n)] for n in (29, 30)
             for step in (1, 0, -11)]
    check(audit["year_cases"] == years, "possible year jumps")
    deltas = {1, *(2 - n for n in (29, 30)), *(1 - n for n in (29, 30)),
              *(r[-1] for r in years)}
    check(set(map(int, counts)) == deltas and len(deltas) == 9, "complete domain")
    for diff in sorted(deltas):
        for base in range(1, 25):
            actual = partitions(grid(base, base + diff))
            check(actual == counts[str(diff)] and actual[4:] == [4, 4, 4], (base, diff))
            check((actual[3] == 4) == (diff % 8 != 0), "upper and lower")
    # Test both criteria outside the calendar grid, including their blind spots.
    for diff in range(24):
        for h in range(1, 13):
            right = h % 12 + 1
            cells = grid(36, 36 + diff, (h, right))
            result_sizes = partitions(cells)
            check((result_sizes[4] == 4) == (diff % 24 != 0), "upper and moving")
            check(all((u + branch - line) % 2 == 0 for (u, _, line), branch
                      in zip(cells, (h, right) * 2)), "branch parity")
            steps = {0, (right - h) % 24, (h - right) % 24}
            check((result_sizes[5] == 4) == (diff not in steps), "lower and moving")
    p = audit["clock_probe"]
    instant = datetime.fromisoformat(p["civil"])
    offset = instant.utcoffset()
    check(offset == timedelta(hours=8) and p["reference_meridian"] == 120, "zone")
    local = instant.replace(tzinfo=None)
    mean = local - offset + timedelta(minutes=p["longitude_east"] * 4)
    check(mean.isoformat() == p["mean_clock_proxy"], "longitude-only approximation")
    check(p["boundary_hours"] == [0, 23] and p["clock_order"] == ["civil", "mean_proxy"],
          "clock order")
    same = [[2 * int((clock + timedelta(hours=int(cut == 23))).date() > local.date())
             + int(clock.hour == 23) for cut in (0, 23)] for clock in (local, mean)]
    check(same == p["grid_index_zero_based"] == [[1, 3], [0, 0]], "shared clock")
    check((same[0][1] // 2) * 2 + same[1][0] % 2 == p["mixed_only_index"] == 2,
          "civil 23 date with mean-clock branch")
    print(f"B1046 {checks} checks, 364 day transitions, 9 deltas and 24 residues")
    if audit["verification"]["checks"] != checks:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
