"""Conditional identification with a known count and a possibly lost hour."""
from pathlib import Path
import json
import runpy

ops = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build, rem = ops["build"], ops["rem"]


def cast(n, h, use_raw):
    return build(n, n+h, (n if use_raw else rem(n, 8))+h)


def observable(a):
    return a["original"], a["move"]


def alternatives(n, h):
    return [other for other in range(1, 13)
            if observable(cast(n, h, True)) == observable(cast(n, other, False))]


def check():
    groups = []
    for lo in (1, 9, 17, 25):
        rows = []
        for n in range(lo, lo+8):
            fixed, lost = [], []
            for h in range(1, 13):
                raw, reduced = cast(n, h, True), cast(n, h, False)
                assert raw["original"] == reduced["original"]
                assert raw["lower"] == rem(rem(n, 8)+h, 8)
                if raw["move"] != reduced["move"]:
                    fixed.append(h)
                for hh in alternatives(n, h):
                    lost.append([h, hh])
            rows.append((fixed, lost))
        assert rows.count(rows[0]) == 8
        fixed, lost = rows[0]
        groups.append(dict(range=[lo, lo+7], different_with_hour=len(fixed)*8,
                           indistinguishable_without_hour=len(lost)*8,
                           matching_hours_raw_then_reduced=lost))
    assert [g["different_with_hour"] for g in groups] == [0, 96, 96, 0]
    assert [g["indistinguishable_without_hour"] for g in groups] == [96, 32, 32, 96]
    assert alternatives(9, 1) == [9] and alternatives(9, 5) == []
    for raw in (True, False):
        assert [h for h in range(1, 13) if cast(9, h, raw)["lower"] == 6] == [5]
    return dict(groups=groups, nine_objects={str(h): dict(raw=cast(9, h, True),
                reduced=cast(9, h, False)) for h in (1, 5, 9)})


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
