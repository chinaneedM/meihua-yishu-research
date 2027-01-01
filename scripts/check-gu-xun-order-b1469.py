"""Test step order with and without local shapes in two passages."""
from itertools import permutations
from pathlib import Path
import json
import runpy

base = Path(__file__).resolve().parents[1]
lib = runpy.run_path(str(base / "scripts/check-gu-xun-steps-b1468.py"))
follow, windows = lib["follow"], lib["windows"]
orders = list(permutations(range(1, 7)))
names = {"蛊": {2:"贲", 5:"无妄"}, "巽": {3:"益", 6:"震"}}
shapes = {"蛊":[(1,0,"乾"), (2,0,"离"), (4,3,"离"), (5,3,"乾")],
          "巽":[(2,0,"离"), (3,0,"震"), (5,3,"离"), (6,3,"震")]}

def accept(h, seq, rule):
    row = follow(h, seq)
    if not all(row[i] == x for i, x in names[h].items()):
        return False
    if rule == "names":
        return True
    if rule == "any":
        return all(x in windows(row[i]) for i, j, x in shapes[h])
    assert rule == "fixed"
    return all(windows(row[i])[j] == x for i, j, x in shapes[h])

def select(rule):
    choices = [{''.join(map(str, seq)) for seq in orders if accept(h, seq, rule)} for h in "蛊巽"]
    a, b = choices
    return {"蛊": sorted(a), "巽": sorted(b), "both": sorted(a & b)}

def tied():
    cands = select("names")["both"]
    out = {}
    for h in "蛊巽":
        for i,j,t in shapes[h]:
            k = h + str(i) + t
            out[k] = [s for s in cands if windows(follow(h, map(int, s))[i])[j] == t]
    return out


def run():
    assert len(orders) == 720
    modes = {m:select(m) for m in ("names","any","fixed")}
    assert [[len(v[k]) for k in ("蛊","巽","both")] for v in modes.values()] == [
        [12,36,4], [4,4,1], [2,4,1]]
    assert modes["fixed"]["蛊"] == ["123456","124356"]
    assert modes["any"]["both"] == modes["fixed"]["both"] == ["123456"]
    anchors = tied()
    small = {k:v for k,v in anchors.items() if len(v)<4}
    assert small == {"蛊1乾":["123456","123546"],"蛊4离":["123456","213456"]}
    assert set(small["蛊1乾"]) & set(small["蛊4离"]) == {"123456"}
    return dict(rules=modes, add_one_to_joint_names=anchors)


if __name__ == "__main__":
    audit = base / "docs/TESTING-THE-ORDER-OF-SIX-CHANGES-B1469.json"
    assert run() == json.loads(audit.read_text(encoding="utf-8"))["data"]["orders"]
    print("PASS B1469: 720 permutations, three readings, eight single constraints")
