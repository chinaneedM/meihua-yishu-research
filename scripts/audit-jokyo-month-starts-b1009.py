"""B1009. Reconstruct the entry days using two historical works, then compare NAOJ."""
import json

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
CYCLE = [STEMS[n % 10] + BRANCHES[n % 12] for n in range(60)]
# Kowa tsureki image 135, left, Genroku 9. No modern dates in the inputs.
STARTS = "戊午 戊子 丁巳 丙戌 丙辰 乙酉 乙卯 乙酉 甲寅 甲申 甲寅 癸未".split()
# Jokyo volume 4, 1 day = 10,000 fen = 1,000,000 miao.
DAY = 1_000_000
EPOCH = 76_900 * 100
YEAR = 3_652_416 * 100 + 96
QI = 15 * DAY + 2184 * 100 + 4


def check():
    assert YEAR == 24 * QI
    distance = 1696 - 1684
    solstice = distance * YEAR + EPOCH
    entries = []
    for m, start in enumerate(STARTS, 1):
        steps = 2*m + 1  # winter solstice to start of spring = three intervals
        whole, fraction = divmod(solstice + steps*QI, DAY)
        ix = whole % 60
        lunar_day = (ix - CYCLE.index(start)) % 60 + 1
        if m < 12:
            span = (CYCLE.index(STARTS[m]) - CYCLE.index(start)) % 60
            assert span in (29, 30) and 1 <= lunar_day <= span
        entries.append([m, start, steps, CYCLE[ix], lunar_day, fraction])
    # Bound the effect of one miao per year, allowing even a change in the qi.
    margin = min(min(row[-1], DAY - row[-1]) for row in entries)
    assert margin > distance**2 + 25*distance
    assert [r[3] for r in entries] == "庚申 庚寅 辛酉 辛卯 辛酉 壬辰 壬戌 癸巳 癸亥 甲午 甲子 乙未".split()
    assert [r[4] for r in entries] == [3, 3, 5, 6, 6, 8, 8, 9, 10, 11, 11, 13]
    assert entries[2][3:5] == ["辛酉", 5] and entries[4][3:5] == ["辛酉", 6]
    return dict(unit_per_day=DAY, solstice_mod_60=solstice % (60*DAY),
                columns=["month", "first", "steps", "term", "day", "fraction_units"],
                entries=entries, min_distance_to_day_boundary=margin,
                sensitivity_limit=distance**2 + 25*distance)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
