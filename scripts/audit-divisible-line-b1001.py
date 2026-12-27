"""B1001. Test line evidence separately from lower-trigram evidence."""
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
ops = runpy.run_path(str(HERE / "audit-stroke-inputs-b992.py"))
build, rem = ops["build"], ops["rem"]


def check():
    u, h = 5+9+6, 10
    total = u + h
    assert (u, total, divmod(total, 8), divmod(total, 6)) == (20, 30, (3, 6), (5, 0))
    rows = {}
    for lower, x in (("sum", total), ("hour", h)):
        for line, y in (("sum", total), ("reduced_upper_plus_hour", rem(u, 8)+h)):
            rows[lower + "/" + line] = build(u, x, y)
    printed = rows["sum/sum"]
    assert (printed["original"], printed["move"], printed["result"]) == ("解", 6, "未济")
    assert [k for k, v in rows.items() if (v["original"], v["move"]) == ("解", 6)] == ["sum/sum"]
    assert rows["hour/sum"]["move"] == 6
    assert rows["sum/reduced_upper_plus_hour"]["original"] == "解"
    # A positive complete group may be retained or removed before assigning six.
    kept = [total]
    while kept[-1] > 6:
        kept.append(kept[-1] - 6)
    assert kept[-1] == rem(total, 6) == 6
    return dict(upper_sum=u, hour=h, keep_final_group=kept,
                remove_all_groups=[total, 5*6, 0], lower_and_line=rows)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
