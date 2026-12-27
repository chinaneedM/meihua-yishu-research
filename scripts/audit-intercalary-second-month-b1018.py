"""B1018. Index from the printed calendar. These contrasts are not historical cases."""
from datetime import date, timedelta
from pathlib import Path
import json
import runpy

cast = runpy.run_path(str(Path(__file__).with_name("audit-season-labels-b996.py")))["cast"]


def check():
    # M39: first day is ren-zi, the month is small, day 15 is the next jie.
    start = date(1697, 3, 23)
    end = date(1697, 4, 21)
    size = (end - start).days
    assert size == 29 and start + timedelta(days=14) == date(1697, 4, 6)
    whole_days = [n for n in range(1, size+1) if n > 15]
    assert whole_days == list(range(16, 30))
    counts = {"compared": 0, "different_upper": 0, "different_moving_line": 0,
              "different_body_half": 0}
    for d in whole_days:
        for h in range(1, 13):
            a, b = (cast(2, m, d, h) for m in (2, 3))
            counts["compared"] += 1
            counts["different_upper"] += a["upper"] != b["upper"]
            counts["different_moving_line"] += a["move"] != b["move"]
            counts["different_body_half"] += (a["move"] <= 3) != (b["move"] <= 3)
            assert b["upper_total"] - a["upper_total"] == b["total"] - a["total"] == 1
    assert list(counts.values()) == [168, 168, 168, 56]
    return dict(excluded_change_day=15, whole_days=whole_days, paired_controls=counts,
                day16_wu_control=[cast(2, m, 16, 7) for m in (2, 3)])


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
