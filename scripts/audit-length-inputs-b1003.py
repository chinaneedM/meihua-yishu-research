"""Which length example distinguishes a raw total from the trigram sum?"""
from pathlib import Path
import json
import runpy

ops = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build, rem = ops["build"], ops["rem"]


def pair(u, l):
    return dict(raw=build(u, l, u+l), reduced=build(u, l, rem(u, 8)+rem(l, 8)))


def check():
    cases = [pair(2, 6), pair(1, 6), pair(9, 5)]
    assert cases[0]["raw"] == cases[0]["reduced"]
    assert cases[1]["raw"] == cases[1]["reduced"]
    assert [(x["reduced"]["original"], x["reduced"]["move"], x["reduced"]["result"])
            for x in cases] == [("困", 2, "萃"), ("讼", 1, "履"), ("姤", 6, "大过")]
    assert (cases[2]["raw"]["move"], cases[2]["raw"]["result"]) == (2, "遁")
    # The position number is bounded by six. Do not invent a fallback for 7 or 8.
    invalid = [[u, l] for u in range(1, 10) for l in range(1, 10)
               if rem(u+l, 8) > 6]
    assert [2, 6] in invalid and [1, 6] in invalid
    distinguish = [[u, l] for u in range(1, 10) for l in range(1, 10)
                   if pair(u, l)["raw"]["move"] != pair(u, l)["reduced"]["move"]]
    assert len(distinguish) == 17 and [9, 5] in distinguish
    return dict(examples=cases, control_domain="1..9 x 1..9",
                input_pairs_separating_sums=distinguish, outside_six_if_mod8=invalid)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
