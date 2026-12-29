"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-SEASONS-AND-FOUR-EARTH-MONTHS-B1092.json"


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

from collections import Counter

assert fresh=={("D",n) for n in [6,7,17,18,19,20,21]}
assert a["readings"]["zhen"]=={"D":3,"H1":3,"W":2,"K":None}
tri=("", "111","110","101","100","011","010","001","000")
elements=" 金金火木木水土土"
wang="木火金水土"
weak="土金木火水"
def label(index,u):
    el=elements[u]
    return "旺" if el==wang[index] else "衰" if el==weak[index] else "未列"

diff=[]
reverse=[]
for month in range(1,13):
    ordinary=(month-1)//3
    override=4 if month%3==0 else ordinary
    for u in range(1,9):
        x,y=label(ordinary,u),label(override,u)
        if x!=y:
            diff.append([month,u,x,y])
        if {x,y}=={"旺","衰"}:
            reverse.append([month,u,x,y])
assert len(diff)==22
assert dict(Counter(str(v[0]) for v in diff))==a["test_design"]["mismatches"]
assert reverse==a["test_design"]["reversals"]==[[3,7,"衰","旺"],[3,8,"衰","旺"],[12,6,"旺","衰"]]

def cast(y,month,d,h,k):
    total=y+month+d+k
    u,v,m=(total-1)%8+1,(total+h-1)%8+1,(total+h-1)%6+1
    lines=tri[v]+tri[u]
    flipped=lines[:m-1]+str(1-int(lines[m-1]))+lines[m:]
    return [u,v,tri.index(lines[2:5]),tri.index(lines[1:4]),tri.index(flipped[3:]),tri.index(flipped[:3])]

for item in a["test_design"]["cases"]:
    args=item["inputs"]
    slots=cast(*args)
    assert item["slots"]==slots
    assert item["reversal_present"]==sorted({u for n,u,_,_ in reverse if n==args[1] and u in slots})
    assert item["any_change"]==sorted({u for n,u,_,_ in diff if n==args[1] and u in slots})
assert a["test_design"]["cases"][-1]["reversal_present"]==[6]
print("B1092 PASS | witness scope | 96 month-trigram cells | three cases with independent line construction")
