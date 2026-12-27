"""B1023. Read each input route before evaluating the operation on its totals."""
from pathlib import Path
import json
import runpy

b = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build, rem = b["build"], b["rem"]


def check():
    rows = {}
    for key, y, m, d, h in [("plum", 5, 12, 17, 9), ("peony", 6, 3, 16, 4)]:
        up = y+m+d
        down = up+h
        rows[key] = build(up, down, down)
        rows[key]["upper_total"] = up
    rows["knock"] = build(1, 5, 1+5+10)
    tones = [1, 4, 3, 3, 1, 1]
    rows["question"] = build(sum(tones[:3]), sum(tones[3:]), sum(tones))
    rows["sign"] = build(7, 8, 15)
    rows["sign_changed"] = build(7, 10, 17)
    sig = [(r["original"], r["move"], r["result"]) for r in rows.values()]
    assert sig == [("革", 1, "咸"), ("姤", 5, "鼎"), ("姤", 4, "巽"),
                   ("升", 1, "泰"), ("剥", 3, "艮"), ("损", 5, "中孚")]
    assert [r["total"] for r in rows.values()] == [43, 29, 16, 13, 15, 17]
    assert [r["upper_total"] for r in list(rows.values())[:2]] == [34, 25]
    # Invert the after-image without using a presumed moving line.
    candidates = [n for n in range(1, 7) if build(7, 2, n)["result"] == "中孚"]
    assert candidates == [5]
    other = build(7, 2, 7+2)
    assert (other["original"], other["move"], other["result"]) == ("损", 3, "大畜")
    assert rem(1+5, 6) == 6 and rem(1+5+10, 6) == 4
    return dict(rows=rows, sign_changed_from_result_only=candidates,
                tone_groups=[tones[:3], tones[3:]], reduced_control=other)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
