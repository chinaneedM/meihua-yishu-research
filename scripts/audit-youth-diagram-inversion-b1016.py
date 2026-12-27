"""B1016. Recover possibilities from the drawn connections without assuming a name."""
from pathlib import Path
import runpy
import json

source = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
lookup, build = source["lookup"], source["build"]


def check():
    cases = []
    count = 0
    for bits, name in lookup.items():
        for index in range(6):
            count += 1
            if bits[:3] != "101" or index < 3:  # unchanged lower Li
                continue
            if bits[1:4] != "010":  # lower nuclear Kan
                continue
            upper = bits[2:5]
            changed = bits[:index] + str(1-int(bits[index])) + bits[index+1:]
            if not {upper, changed[3:]} <= {"100", "011"}:
                continue
            cases.append(dict(original=name, move=index+1, nuclear=lookup[bits[1:4]+upper],
                              result=lookup[changed], bottom_up=bits,
                              upper_nuclear=upper, upper_after=changed[3:]))
    assert count == 384
    assert sorted((x["original"], x["move"], x["nuclear"], x["result"]) for x in cases) == [
        ("明夷", 4, "解", "丰"), ("贲", 5, "解", "家人")]
    xun = [x for x in cases if x["upper_after"] == "011"]
    assert len(xun) == 1 and xun == [x for x in cases if x["move"] == 5]
    direct = build(7, 3, 7+3+7)
    assert all(direct[k] == xun[0][k] for k in ("original", "move", "nuclear", "result"))
    return dict(states=count, wood_only=sorted(cases, key=lambda x: x["move"]),
                require_changed_xun=xun, from_printed_counts=direct)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
