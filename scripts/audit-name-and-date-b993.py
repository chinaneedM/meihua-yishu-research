"""Separate the printed arithmetic from changing one premise at a time."""
import json
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
build = runpy.run_path(str(here / "audit-stroke-inputs-b992.py"))["build"]


def check():
    name = {}
    date = {}
    for label, first, add in (("printed", 9, 8), ("follow_water", 9, 6),
                              ("reduce_wood", 1, 8), ("reduce_water", 1, 6)):
        name[label] = build(9, 4, first + 4 + add)
    prefix = 1 + 8 + 15
    raw = prefix + 7
    for label, total in (("printed", raw), ("reduce_prefix", 8+7),
                         ("add_hour_to_both_indices", 8+7+7),
                         ("reduce_whole", 7)):
        date[label] = build(prefix, raw, total)
    for group, target, expected in [
        (name, "无妄", [(21,3,"同人"), (19,1,"否"), (13,1,"否"), (11,5,"噬嗑")]),
        (date, "谦", [(31,1,"明夷"), (15,3,"坤"), (22,4,"小过"), (7,1,"明夷")])
    ]:
        assert {r["original"] for r in group.values()} == {target}
        assert [(r["total"], r["move"], r["result"]) for r in group.values()] == expected
    assert raw - 7 == 24
    return dict(name=name, date=date)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
