"""Two checks on the printed supplement. --solar repeats a modern control,
not a reconstruction of Japan's historical calendar. Python 3.10+, optional pyswisseph.
"""
from datetime import date
from itertools import product
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
ALG = runpy.run_path(str(ROOT/"scripts/audit-month-body-b973.py"))
LINES = ALG["lines"]()
BY_BITS = {x: name for name, x in LINES.items()}
TRI = ALG["TRI"]
ALL = range(1, 13)
DATES = ["1748-05-31", "1760-06-17", "1760-06-29", "1760-07-03",
         "1760-07-09", "1760-07-12", "1760-07-14", "1760-07-18"]


def flip(name, pos):
    x = LINES[name]
    return BY_BITS[x[:pos-1]+str(1-int(x[pos-1]))+x[pos:]]


def chart(y, m, d, h):
    upper_sum = y+m+d
    total = upper_sum+h
    name = BY_BITS[TRI[(total-1)%8]+TRI[(upper_sum-1)%8]]
    pos = (total-1)%6+1
    return [upper_sum, total, name, pos, flip(name, pos)]


def test():
    # Only year, month, day, hour labels are tried. No selection from feedback.
    assert flip("困", 5) == "解" and flip("革", 3) == "随"
    assert {(t%8 or 8,t%6 or 6) for t in range(1,25)} == {
        (low, move) for low in range(1,9) for move in range(1,7) if (low-move)%2 == 0}
    a = [[y,h] for y,h in product(ALL,repeat=2) if chart(y,5,5,h)[2:4] == ["巽",5]]
    b = [[m,h] for m,h in product(ALL,repeat=2) if chart(5,m,17,h)[2:] == ["困",5,"解"]]
    c = [[m,h,chart(5,m,21,h)[3]] for m,h in product(ALL,repeat=2)
         if chart(5,m,21,h)[2] == "革"]
    assert a == [[11,8]] and not b and c == [[8,1,5],[8,9,1]]
    assert chart(5,5,5,8) == [15,23,"艮",5,"渐"]
    assert chart(5,4,5,8) == [14,22,"坎",4,"困"]
    assert (date(1760,7,18)-date(1760,7,14)).days == 4
    return dict(wind_5=a, lake_water_5=b, revolution_base=c,
                fifth=chart(5,5,5,8), fourth=chart(5,4,5,8))


def solar():
    import swisseph as swe
    results = {}
    for day in DATES:
        d = date.fromisoformat(day)
        jd = swe.julday(d.year,d.month,d.day,3.0,swe.GREG_CAL)
        values = []
        for shift in (-1, 0, 1):
            angles, flags = swe.calc_ut(jd+shift, swe.SUN, swe.FLG_MOSEPH)
            assert flags & swe.FLG_MOSEPH
            values.append(round(angles[0], 5))
        results[day] = values
    assert [sum(1 for x in (45,75,105) if x <= row[1])+3 for row in results.values()] == [4,5,5,5,6,6,6,6]
    assert all(not (v[0] <= t <= v[2]) for v in results.values() for t in (45,75,105))
    return results


if __name__ == "__main__":
    f, = (ROOT/"docs").glob("*-B984.json")
    snapshot = json.loads(f.read_text(encoding="utf-8"))
    assert test() == snapshot["constraints"]
    if "--solar" in sys.argv:
        assert solar() == snapshot["longitudes"]
    print("B984 PASS: three readings, two hypothetical month inputs" +
          (", eight solar controls" if "--solar" in sys.argv else ""))
