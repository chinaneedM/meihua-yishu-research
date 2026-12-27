"""B1019. Calendar entries in four seasons, not a strength rule for divination."""
from datetime import date, timedelta
from pathlib import Path
import json
import runpy

base = runpy.run_path(str(Path(__file__).with_name("audit-jokyo-month-starts-b1009.py")))
CYCLE, BRANCHES = base["CYCLE"], base["BRANCHES"]
DAY, QI = base["DAY"], base["QI"]
START = base["EPOCH"] + 13 * base["YEAR"]
EARTH = 12 * DAY + 1747 * 100 + 23
# Month starts and following li dates checked separately against NAOJ.
# Last two columns are the readings of the almanac. Branches are normalized.
OBS = [
    (1, "九年十二月", "癸未", "1696-12-24", "1697-02-04", 25, "卯", 1),
    (7, "十年闰二月", "壬子", "1697-03-23", "1697-05-06", 27, "午", 7),
    (13, "十年六月", "己酉", "1697-07-18", "1697-08-06", 1, "戌", 5),
    (19, "十年九月", "戊寅", "1697-10-15", "1697-11-05", 4, "寅", 3),
]


def clocks(frac):
    # Alternative readings of the ke. Keep the half-branch boundary explicit.
    center, rem = divmod(frac * 12, DAY)
    branch = BRANCHES[(center + (rem >= DAY//2)) % 12]
    within = (rem + DAY//2) % DAY
    half, residue = divmod(within, DAY//2)
    return branch, 4*half + residue//120000, within*8//DAY


def check():
    assert 30 * EARTH == base["YEAR"] - 6
    out = []
    for step, label, stem, day0, li, day, branch, ke in OBS:
        term = START + step*QI
        whole, frac = divmod(term + EARTH, DAY)
        lunar = (whole - CYCLE.index(stem)) % 60 + 1
        assert lunar == day
        stamp = date.fromisoformat(day0) + timedelta(days=lunar-1)
        gap = (term + 2*QI)//DAY - whole
        assert stamp + timedelta(days=gap) == date.fromisoformat(li)
        assert clocks(frac) == (branch, ke, ke)
        # No claim to a single historical clock mapping from four matches.
        out.append(dict(step=step, term_day=CYCLE[term//DAY % 60],
                        entry_day=CYCLE[whole % 60], month=label, day=lunar,
                        civil=stamp.isoformat(), until_li=gap, fraction=frac,
                        branch=branch, ke=ke))
    assert [r["until_li"] for r in out] == [18, 18, 19, 18]
    assert (START+7*QI) % (60*DAY) == 2360876
    assert ((START+7*QI)//DAY-CYCLE.index("壬子")) % 60 + 1 == 15
    return dict(earth_units=EARTH, units_per_day=DAY, data=out,
                month_and_term_held_fixed=[26, 28], four_beginnings_minus_18_fails=[13])


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
