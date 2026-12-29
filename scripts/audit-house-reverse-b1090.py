"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-THREE-HOUSES-AND-CHANGED-HEXAGRAMS-B1090.json"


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

from itertools import product
from collections import Counter

# Each string goes from the bottom line up. Positions 1..8 are Qian to Kun.
tri = ("", "111", "110", "101", "100", "011", "010", "001", "000")
def cast(s,h,k):
    u,v,m = (s+k-1)%8+1, (s+k+h-1)%8+1, (s+k+h-1)%6+1
    x = tri[v]+tri[u]
    y = x[:m-1]+("0" if x[m-1]=="1" else "1")+x[m:]
    inner = [tri.index(x[2:5]),tri.index(x[1:4])]
    change = [tri.index(y[3:]),tri.index(y[:3])]
    return {"p":[u,v], "m":m, "i":inner, "c":change, "t":sum([u,v]+inner+change)}

assert fresh == {("D",39)}
assert len(pages)==11
assert a["text"]["D"]["han_add"]==a["text"]["W"]["han_add"]==21
assert a["text"]["H2"]["han_add"]==31
rows = [cast(16,7,k) for k in (4,6,21,31,1)]
assert rows == a["calculation"]["charts"]
assert [r["c"] for r in rows[:3]]==[[4,4],[8,5],[5,2]]
assert [r["i"] for r in rows[:3]]==[[2,5],[3,2],[7,8]]
assert [r["t"] for r in rows[:3]]==[22,29,31]
assert [r["m"] for r in rows[:3]]==[3,5,2]
R = range(1,25)
H = range(1,13)
def base_matches(hours):
    return [[s,h] for s,h in product(R,hours)
            if cast(s,h,4)["c"] == [4,4] and cast(s,h,6)["c"] == [8,5]]

assert base_matches(H)==[[16,7]]
assert base_matches(R)==[[8,15],[16,7],[24,23]]
assert [k for k in R if cast(16,7,k)["c"]==[5,2]]==[21]
hits=Counter()
solutions=[]
for s,h,k in product(R,H,R):
    c=[cast(s,h,z) for z in (4,6,k)]
    for field in ("p","i","m","c","t"):
        if all(row[field]==ref[field] for row,ref in zip(c,rows)):
            hits[field]+=1
            if field=="t":
                solutions.append([s,h,k])
    if [r["t"] for r in c]==[27,29,31]:
        hits["alt"]+=1
    if c[2]["c"]==[5,2]:
        hits["wh"]+=c[0]["c"]==[4,4]
        hits["th"]+=c[1]["c"]==[8,5]
    assert cast(s,h,k+24)==c[2]
hits.setdefault("alt",0)
assert dict(hits)==a["calculation"]["matches"]
assert solutions==[[16,7,1],[16,7,21]]
print("B1090 PASS | witness readings, two changed hexagrams, 6912 triples, unit controls")
