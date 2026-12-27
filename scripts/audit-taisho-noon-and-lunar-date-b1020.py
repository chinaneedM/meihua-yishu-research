"""B1020. Japanese central standard time throughout. No inferred time zones."""
from datetime import datetime, timedelta, date
from pathlib import Path
import json
import runpy

cast = runpy.run_path(str(Path(__file__).with_name("audit-season-labels-b996.py")))["cast"]


def check():
    moons = [datetime(1922, 2, 27, 3, 48), datetime(1922, 3, 28, 22, 3)]
    assert (moons[1].date() - moons[0].date()).days == 29
    rows = []
    for d, tenths, expected in [(15, 163, 17), (28, 293, 1), (29, 6, 2)]:
        noon = datetime(1922, 3, d, 12)
        prev = max(m for m in moons if m <= noon)
        minutes = (noon - prev) // timedelta(minutes=1)
        assert (minutes*10+720)//1440 == tenths
        first = max(m.date() for m in moons if m.date() <= noon.date())
        day = (noon.date() - first).days + 1
        assert day == expected
        rows.append([d, prev.isoformat(timespec="minutes"), minutes, tenths, day, tenths//10+1])
    assert [r[4] == r[5] for r in rows] == [True, False, False]
    assert date(1922, 3, 28) + timedelta(days=14) == date(1922, 4, 11)
    printed = cast(11, 3, 15, 10)
    term = cast(11, 2, 15, 10)
    old_date = cast(11, 2, 17, 10)
    ordinal = cast(11, 4, 15, 10)
    assert old_date["inputs"] != ordinal["inputs"]
    assert {k for k in old_date if old_date[k] != ordinal[k]} == {"inputs"}
    assert (old_date["upper_total"], old_date["total"], old_date["original"],
            old_date["move"], old_date["result"]) == (30, 40, "比", 4, "萃")
    assert [r["upper_total"] for r in (printed, term, old_date)] == [29, 28, 30]
    return dict(columns=["March day", "last new moon at noon", "minutes", "age in tenths",
                         "old calendar day", "integer part of age plus one"], rows=rows,
                printed=printed, term=term, old_date=old_date, branch_number=ordinal)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
