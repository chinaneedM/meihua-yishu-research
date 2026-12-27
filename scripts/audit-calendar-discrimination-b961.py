"""B961. Offline audit by default. --raw reads local HKO annual text tables.
--ephemeris requires a separately installed pyswisseph. No network, no runtime changes.
"""
import argparse
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re

DOCS = Path(__file__).resolve().parents[1] / "docs"
AUDIT = DOCS / "CALENDAR-DISCRIMINATION-AND-CONTROLS-B961.json"
YEARS = tuple(range(1905, 2101, 12))
ONE = timedelta(days=1)
URL = "https://www.hko.gov.hk/tc/gts/time/calendar/text/files/T{}c.txt"
# Lunar ordinal month, ordinal day, hour number, preceding/next solar term, hour interval.
TARGETS = {
    "plum": (12, 17, 9, "小寒", "立春", 15, 17),
    "peony": (3, 16, 4, "清明", "立夏", 5, 7),
}
SPECIAL = {"1917-05-06": 45, "1977-02-04": 315, "2061-05-05": 45}


def read_tables(root):
    files, sample = {}, []
    for y in YEARS:
        rows, terms = {}, {}
        for yr, branch in [(y-1, "辰"), (y, "巳")]:
            raw = (root / f"T{yr}c.txt").read_bytes()
            lines = raw.decode("utf-8-sig").splitlines()
            assert str(yr) in lines[0] and branch in lines[0]
            expect = date(yr, 1, 1)
            for number, line in enumerate(lines, 1):
                match = re.match(r"(\d+)年(\d+)月(\d+)日\s+(\S+)\s+星期([一二三四五六日])\s*(\S*)", line)
                if not match:
                    continue
                dt = date(*map(int, match.groups()[:3]))
                assert dt == expect and dt.year == yr
                assert match[5] == "一二三四五六日"[dt.weekday()]
                rows[dt] = (match[4], number)
                expect += ONE
                if match[6]:
                    terms[yr, match[6]] = dt
            assert expect == date(yr+1, 1, 1)
            assert sum(k[0] == yr for k in terms) == 24
            files[str(yr)] = dict(url=URL.format(yr), sha256=sha256(raw).hexdigest(),
                                  days=(expect - date(yr, 1, 1)).days)
        # The twelfth month begins before the snake year's new year.
        # Starting in the previous December alone would miss January starts.
        new_year, = [d for d, (label, _) in rows.items() if label == "正月" and d.year == y]
        for key, (month, day, _, first, last, _, _) in TARGETS.items():
            label = "十二月" if month == 12 else "三月"
            a, b = terms[y, first], terms[y, last]
            prior = terms[y-1, "大雪"] if month == 12 else terms[y, "驚蟄"]
            later = terms[y, "驚蟄"] if month == 12 else terms[y, "芒種"]
            for leap in (False, True):
                starts = [d for d, (s, _) in rows.items()
                          if s == ("閏" if leap else "") + label and
                          (date(y-1, 12, 1) <= d < new_year if month == 12
                           else new_year < d < date(y, 7, 1))]
                if not starts and leap:
                    continue
                start, = starts
                test = start + (day-1)*ONE
                assert rows[test][0] == ("十七" if day == 17 else "十六")
                assert rows[start + 28*ONE][0] == "廿九"
                nxt = min(d for d, (s, _) in rows.items() if d > start and s.endswith("月"))
                assert (nxt-start).days in (29, 30) and prior < start < nxt <= later
                sample.append(dict(year=y, example=key, leap=leap, first=str(start),
                                   date=str(test), stop_exclusive=str(nxt), begin=str(a), end=str(b),
                                   source_lines=[rows[x][1] for x in [start, test, a, b, nxt]]))
    return dict(files=files, sample=sample)


def solve():
    import swisseph as swe
    times, clocks = {}, {}

    def clock_at(iso, offset, start):
        # Synthetic longitude 114 E. The instant is identical on all three clocks.
        j = start + offset / 86400
        angles, flags = swe.calc_ut(j, swe.SUN, swe.FLG_MOSEPH | swe.FLG_EQUATORIAL)
        assert flags & swe.FLG_MOSEPH and flags & swe.FLG_EQUATORIAL
        apparent = ((swe.sidtime(j) + (114 - angles[0])/15 + 12) % 24) * 3600
        mean = offset - 6*240
        assert abs(apparent - mean - swe.time_equ(j)*86400) < 0.2
        clocks[iso] = [round(x, 2) for x in (offset, mean, apparent)]

    for iso, angle in SPECIAL.items():
        dt = date.fromisoformat(iso)
        start = swe.julday(dt.year, dt.month, dt.day, -8.0)
        def residual(jd):
            result, flags = swe.calc_ut(jd, swe.SUN, swe.FLG_MOSEPH)
            assert flags & swe.FLG_MOSEPH
            return (result[0] - angle + 180) % 360 - 180
        lo, hi = start, start + 1
        assert residual(lo) < 0 < residual(hi)
        for _ in range(38):
            mid = (lo + hi) / 2
            if residual(mid) < 0:
                lo = mid
            else:
                hi = mid
        assert abs(swe.solcross_ut(angle, start, swe.FLG_MOSEPH) - hi) * 86400 < 1
        times[iso] = round((hi - start) * 86400, 2)
        clock_at(iso, times[iso], start)
        if iso == "1977-02-04":
            for seconds in (6*3600, 6*3600 + 50*60):
                clock_at(f"{iso}+{seconds}", seconds, start)
    return dict(engine=swe.version, seconds_from_ut_plus_eight_midnight=times, clocks=clocks)


def cast(y, m, d, h):
    assert 1 <= y <= 12 and 1 <= m <= 12 and 1 <= d <= 30 and 1 <= h <= 12
    a = y + m + d
    b = a + h
    return [a, b, a % 8 or 8, b % 8 or 8, b % 6 or 6]


def classify(a, b, t):
    if t in (a, b):
        return "on"
    return "within" if a < t < b else "outside"


def compute(tables, eph):
    times = eph["seconds_from_ut_plus_eight_midnight"]
    assert len(tables["files"]) == 34 and sum(x["days"] for x in tables["files"].values()) == 12427
    sample = tables["sample"]
    regular = [r for r in sample if not r["leap"]]
    extras = [r for r in sample if r["leap"]]
    assert [(r["year"], r["example"]) for r in regular] == [(y, k) for y in YEARS for k in TARGETS]
    assert [r["date"] for r in extras] == ["2061-05-05"]
    bins = {"plum": Counter(), "peony": Counter()}
    edge = {"first": Counter(), "day29": Counter()}
    windows, diff, day_diff = {}, [], []
    for r in sample:
        key = r["example"]
        m, d, h, _, _, start, stop = TARGETS[key]
        a, b, t, first, nxt = (date.fromisoformat(r[f]) for f in ("begin", "end", "date", "first", "stop_exclusive"))
        assert t == first + ONE * (d-1) and (nxt - first).days in (29, 30)
        assert a < t <= b
        if not r["leap"]:
            bins[key][classify(a, b, t)] += 1
            edge["first"][classify(a, b, first)] += 1
            edge["day29"][classify(a, b, first + 28*ONE)] += 1
        if t == b:
            moment = times[str(t)]
            relation = ("before" if moment >= stop*3600 else
                        "after" if moment <= start*3600 else "straddles")
            windows[str(t)] = [relation, round(max(moment-stop*3600, start*3600-moment, 0)/60, 1)]
            if not r["leap"]:
                day_diff.append(str(t))
                assert relation != "straddles"
                if relation == "after":
                    diff.append(str(t))
    assert set(windows) == set(SPECIAL)
    assert diff == ["1977-02-04"] and day_diff == ["1917-05-06", "1977-02-04"]
    assert all(c == {"within": 16, "on": 1} for c in bins.values())
    # Hold the day and hour fixed. Separate year-only, month-only and joint change.
    x = times["1977-02-04"]
    assert abs(x - (6*3600 + 34*60)) < 60 and 6*3600 < x < (6*3600 + 50*60)
    panels = {}
    for h in (9, 4):
        p = {name: cast(y, m, 17, h) for name, y, m in
             [("fixed", 5, 12), ("year_only", 6, 12), ("month_only", 5, 1), ("both", 6, 1)]}
        assert len({tuple(v[2:]) for v in p.values()}) == 4
        panels[str(h)] = p
    assert panels["9"]["fixed"] == [34, 43, 2, 3, 1]
    assert cast(6, 3, 16, 4) == [25, 29, 1, 5, 5]
    clocks = eph["clocks"]
    for k, v in clocks.items():
        assert abs(v[0] - v[1] - 1440) < 0.01 and abs(v[2] - v[1]) < 1200
        if k in SPECIAL:
            assert v[0] == times[k]
    assert min(clocks["1917-05-06"]) > 7*3600
    assert max(clocks["1977-02-04"]) < 15*3600
    assert max(clocks["2061-05-05"][1:]) < 7*3600 < clocks["2061-05-05"][0]
    for a, b, c in zip(clocks["1977-02-04+21600"], clocks["1977-02-04"],
                       clocks["1977-02-04+24600"]):
        assert 5*3600 <= a < b < c < 7*3600
    return dict(ordinary_bins=bins, edge_controls=edge, crossing_and_gap_minutes=windows,
                different_month_by_instant=diff, different_month_by_civil_date=day_diff,
                feb_1977=panels, may_1917=[cast(6, m, 16, 4) for m in (3, 4)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--ephemeris", action="store_true")
    args = parser.parse_args()
    data = json.loads(AUDIT.read_text(encoding="utf-8"))
    if args.raw:
        assert read_tables(args.raw) == data["tables"]
    if args.ephemeris:
        model = solve()
        for k, v in model["clocks"].items():
            assert all(abs(x-y) < 1 for x, y in zip(v, data["ephemeris"]["clocks"][k]))
        current = model["seconds_from_ut_plus_eight_midnight"]
        for k, value in data["ephemeris"]["seconds_from_ut_plus_eight_midnight"].items():
            assert abs(current[k] - value) < 1
    assert compute(data["tables"], data["ephemeris"]) == data["results"]
    print("PASS B961", "raw" if args.raw else "snapshot", "engine" if args.ephemeris else "stored moments")
