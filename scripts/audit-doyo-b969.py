"""B969 历书同年/次年对照。只算时间，不返回卦气。
python3 scripts/audit-doyo-b969.py [--solar]
--solar additionally checks the published ephemeris estimates (pyswisseph 2.10.3.2).
"""
from datetime import datetime, timedelta
from decimal import Decimal
import json
from pathlib import Path
import sys

# T11 图27，中央标准时。各行按节、土用、四立顺序。
PRINT = [
    ("冬", 285, "01-06 11:17", "01-18 06:04", "02-04 23:07"),
    ("春", 15, "04-05 22:58", "04-18 04:45", "05-06 16:53"),
    ("夏", 105, "07-08 07:58", "07-20 21:57", "08-08 17:38"),
    ("秋", 195, "10-09 11:10", "10-21 13:36", "11-08 13:46"),
]
YEAR = Decimal("365.242233952291")
SPAN = Decimal("12.1747411317")
OFFSET = timedelta(microseconds=int(SPAN * 86400 * 10**6))
FMT = "%m-%d %H:%M"


def printed():
    assert abs(YEAR / 30 - SPAN) < Decimal("5e-11")
    assert abs(YEAR / 24 - Decimal("15.2184264147")) < Decimal("5e-11")
    rows = []
    for season, deg, *values in PRINT:
        prev, day, end = [datetime.strptime("1922-" + s, "%Y-" + FMT) for s in values]
        assert prev < day < end
        fixed = end - timedelta(days=18)
        mixed = prev + OFFSET
        rows.append(dict(season=season, entry_longitude=deg + 12,
                         printed=values, interval_minutes=(end-day)//timedelta(minutes=1),
                         date_gap=(end.date()-day.date()).days,
                         minus18=fixed.strftime(FMT), plus_span=mixed.strftime(FMT + ":%S"),
                         same_day=[day.date() == x.date() for x in (fixed, mixed)]))
    assert [r["date_gap"] for r in rows] == [17, 18, 19, 18]
    assert [sum(r["same_day"][k] for r in rows) for k in range(2)] == [2, 4]
    return rows


def solar():
    import swisseph as swe
    rows = []
    for year in (1922, 1923):
        for season, deg, *values in PRINT:
            start = swe.julday(year, 1, 1, 0)
            angles = (deg, deg+12, deg+30)
            local = []
            for angle in angles:
                ut = swe.solcross_ut(angle, start, swe.FLG_MOSEPH)
                pos, _ = swe.calc_ut(ut, swe.SUN, swe.FLG_MOSEPH)
                assert abs(pos[0]-angle) < 1e-6
                local.append(datetime(2000, 1, 1, 21) + timedelta(days=ut-2451545))
            if year == 1922:
                err = [(t-datetime.strptime("1922-"+s, "%Y-"+FMT)).total_seconds()
                       for t, s in zip(local, values)]
                assert max(map(abs, err)) < 90
            else:
                err = []
            nominal = [local[1], local[0]+OFFSET, local[2]-timedelta(days=18)]
            rows.append(dict(year=year, season=season,
                             times=[(t+timedelta(microseconds=500000)).strftime(FMT+":%S") for t in local],
                             residual_seconds=[round(x, 1) for x in err],
                             day_comparison=[t.strftime("%m-%d") for t in nominal]))
    separated = [r for r in rows if r["day_comparison"][0] != r["day_comparison"][1]]
    assert [(r["year"],r["season"]) for r in separated] == [(1923, "夏")]
    assert separated[0]["day_comparison"] == ["07-21", "07-20", "07-21"]
    return rows


if __name__ == "__main__":
    p = Path(__file__).resolve().parents[1] / "docs/DOYO-ENTRY-AND-CALENDAR-CONTROLS-B969.json"
    record = json.loads(p.read_text(encoding="utf-8"))
    assert printed() == record["printed"]
    if "--solar" in sys.argv:
        assert solar() == record["solar"]
    print("B969 PASS", "4 printed rows", "8 solar rows" if "--solar" in sys.argv else "solar unchecked")
