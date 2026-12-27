"""Printed sums, a proposed day reset, and an adjacent nuclear drawing."""
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ops = runpy.run_path(str(HERE / "audit-stroke-inputs-b992.py"))
names, build, trigram = (ops[x] for x in ("lookup", "build", "trigrams"))


def check():
    def example(day):
        upper = 1 + 3 + day
        total = upper + 7
        return dict(day=day, before_hour=upper, **build(upper, total, total))

    given, proposed = example(10), example(10-5+1)
    assert [given[k] for k in ("before_hour", "total", "upper", "lower", "move")] == [14, 21, 6, 5, 3]
    assert [given[k] for k in ("original", "result", "nuclear")] == ["井", "坎", "睽"]
    assert [proposed[k] for k in ("before_hour", "total", "original", "move", "result")] == [10, 17, "夬", 5, "大壮"]
    assert [d for d in range(1, 31) if example(d)["total"] == 21] == [10]
    lower_first = trigram[given["lower"]-1] + trigram[given["upper"]-1]
    # Independent transcription of the diagrams as printed, from the top.
    drawn = "110010"[::-1]
    drawn_inner = "100001"[::-1]

    def identify(bits):
        inner = bits[1:4] + bits[2:5]
        return dict(bits=bits, name=names[bits], inner=inner, nuclear=names[inner])

    a, b = identify(lower_first), identify(drawn)
    assert lower_first == "011010" and drawn == lower_first[3:] + lower_first[:3]
    assert b == dict(bits="010011", name="涣", inner=drawn_inner, nuclear="颐")
    assert (a["name"], a["nuclear"]) == ("井", "睽")
    # In the figure the third line is yin, unlike the worked example.
    assert (lower_first[2], drawn[2]) == ("1", "0")
    return dict(printed=given, day_reset_control=proposed, from_numbers=a, from_drawing=b)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
