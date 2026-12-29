"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/QIAN-LI-AND-THE-SCOPE-OF-ABSENT-EARTH-B1117.json"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


a = read(AUDIT)
idx = {e["id"]: e for e in read("docs/philology/TERM-OCCURRENCE-INDEX-R1.json")["entries"]}
source = {e["id"]: e for e in read("docs/SOURCE-REGISTRY-R1.json")["sources"]}
pages = {(v["witness"], v["pdf_page"]): v for v in a["views"]}
assert len(pages) == len(a["views"])
for (k, n), v in pages.items():
    w = a["witnesses"][k]
    assert v["zero_based"] == n - 1 and 1 <= n <= w["pdf_pages"]
    assert re.fullmatch(r"turn[0-9]+view[0-9]+", v["receipt"])
    assert n in source[w["source"]]["recheck_" + a["batch"]]["pages"]
for entry in a["entries"]:
    ref = idx[entry["id"]]
    assert ref["audit"] == AUDIT and ref["entry_id"] == entry["id"]
    assert ref["term"] == entry["term"] and ref["status"] == entry["status"]
    assert set(entry["support"]) <= source.keys()
    assert entry["limit"] and entry["alternatives"]
fresh = {k for k, v in pages.items() if v["coverage"] == "new_page"}
assert len(fresh) == a["ledger"]["new_page_coverage"]
assert not a["ledger"]["production_software_changed"]
assert a["ledger"]["new_predictive_validation"] == a["ledger"]["new_rules"] == 0

G = "乾兌離震巽坎艮坤"
patterns = [7, 3, 5, 1, 6, 2, 4, 0]


def name(bits):
    return G[patterns.index(bits & 7)]


def roles(top, bottom, moving):
    raw = (patterns[top - 1] << 3) + patterns[bottom - 1]
    change = raw ^ (1 << (moving - 1))
    pair = name(raw >> 3) + name(raw)
    return ((pair if moving <= 3 else pair[::-1]) + name(raw >> 2) +
            name(raw >> 1) + name(change if moving <= 3 else change >> 3))


def edges(r):
    element = dict(zip(G, "金金火木木水土土"))
    gives = dict(zip("金水木火土", "水木火土金"))
    letters = "BUTLV"
    result = [[], [], []]
    for i, src in enumerate(r):
        for j, dst in enumerate(r):
            if gives[element[src]] == element[dst]:
                result[0 if j == 0 else 1 if i == 0 else 2].append(letters[i] + "→" + letters[j])
    return result

from itertools import product

assert [o["ks"] for o in read(a["prior"][0])["probes"]] == [[],["坤"],["艮"],["坤","艮"]]


def charts(body="乾", mode=None):
    ans = []
    for x,y,m in product(range(1,9),range(1,9),range(1,7)):
        r = roles(x,y,m)
        if r[0] != body:
            continue
        new = r[0]+r[4] if m <= 3 else r[4]+r[0]
        if x == y == 1:
            if mode == "omit":
                continue
            if mode == "pair":
                r = r[:2]+new+r[4]
            if mode == "inner":
                up, down = [G.index(z)+1 for z in new]
                r = r[:2]+roles(up,down,1)[2:4]+r[4]
        ans.append(dict(input=G[x-1]+G[y-1]+str(m),roles=r[1:],
                        changed=new,arithmetic=m%2 == y%2))
    return ans


def tally(charts, slots=(0,1,2,3)):
    results = [[0]*4 for _ in range(2)]
    for item in charts:
        word = "".join(item["roles"][i] for i in slots)
        column = ("坤" in word) + 2*("艮" in word)
        results[0][column] += 1
        if "離" in word:
            results[1][column] += 1
    return results


def joint(chart):
    r = chart["roles"]
    return "離" in r and ("坤" in r or "艮" in r)


def cast(y, month, day, hour):
    s = y + month + day
    t = s + hour
    return G[(s-1)%8]+G[(t-1)%8]+str((t-1)%6+1)


q, dui = charts(), charts("兌")
assert len(q) == len(dui) == 48
profile = a["profiles"]
assert tally(q) == profile["qian"] == [[26,5,10,7],[16,2,6,0]]
assert tally(q,(0,1,2)) == profile["before"] == [[33,3,9,3],[18,0,0,0]]
assert tally(q,(0,)) == profile["primary"]
assert tally(q,(1,2)) == profile["both_mutual"]
assert tally(q,(0,3)) == profile["primary_change"]
assert tally(dui) == profile["dui"]
seen = set()
for row in q:
    x = row["input"]
    t = ("体上" if int(x[2]) <= 3 else "体下", x[:2], row["roles"][:3])
    seen.add(t)
    assert not ("離" in t[2] and set(t[2]) & set("坤艮"))
assert len(seen) == 16 and seen == set(map(tuple,a["original_only"]))
assert [x for x in q if joint(x)] == a["joint"]
assert len(a["joint"]) == 8
assert all(sum(g in "坤艮" for g in x["roles"]) == 1 for x in a["joint"])
assert sum(x["roles"][-1] == "離" for x in a["joint"]) == 3
for tag, mode in [("no_pure","omit"), ("two_changed_halves","pair"), ("mutual_after_change","inner")]:
    group = charts(mode=mode)
    assert profile[tag] == tally(group)
    assert [x for x in group if joint(x)] == a["joint"]
assert [x for x in dui if set("坤艮離") <= set(x["roles"])] == a["counterexample"]
assert [x["input"] for x in a["counterexample"]] == ["艮兌4"]
reachable = {cast(1,1,d,h) for d in range(1,25) for h in range(1,13)}
assert {x["input"] for x in q if x["arithmetic"]} == {x["input"] for x in q} & reachable
assert "震乾6" not in reachable
assert tally([x for x in q if x["arithmetic"]]) == profile["qian_time"]
for y,mo,d,h,t,label,r in a["controls"]["same_day"]:
    assert y+mo+d+h == t and cast(y,mo,d,h) == label
    assert next(x["roles"] for x in q if x["input"]==label) == r
assert a["additional_condition"] is None and a["forecast"] is False
print("B1117 PASS | 16 base triples | 8 joint configurations | Dui exception | no outcome")
