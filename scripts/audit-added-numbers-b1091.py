"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-CHAIR-PILLOW-AND-ADDED-NUMBERS-B1091.json"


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

from collections import Counter, defaultdict
from itertools import product

def cast(x,y,z):
    return ((x-1)%8+1,(y-1)%8+1,(z-1)%6+1)

def modes(s,h,k):
    t=s+h
    return (cast(s,t,t),cast(s+k,t+k,t+k),cast(s,t+k,t+k),cast(s,t,t+k))

assert len(pages)==20 and fresh=={('D',1)}
assert a["stories"]["K"]["chair_input"]=="所置年月日時"
assert all(p["chair_inscribed"]=="某年月日" for p in a["stories"].values())
assert all(p["actual_input"] is None and p["additional_number"] is None
           for p in a["stories"].values())
R,H=range(1,25),range(1,13)
for s,h,k in product(R,H,R):
    u,x,y,z=modes(s,h,k)
    assert (u==x)==(u==y)==(k%24==0)
    assert (u==z)==(k%6==0)
    assert (x==y)==(x==z)==(y==z)==(k%8==0)
    assert (len({u,x,y,z})==4)==(k%6!=0 and k%8!=0)
    assert modes(s,h,k)==modes(s,h,k+24)
    assert modes(s+k,h,0)[0]==x
    if h+k<=12:
        assert modes(s,h+k,0)[0]==y
    if k%2:
        assert all(((b-c)%2==1)==(j==3) for j,(_,b,c) in enumerate((u,x,y,z)))
assert Counter(len(set(modes(16,7,k))) for k in R)=={1:1,2:2,3:3,4:18}
assert [list(x) for x in modes(16,7,1)]==a["probe"]["example"]
def inverse(s_values,h_values):
    by_chart=defaultdict(set)
    for s,h in product(s_values,h_values):
        for i,p in enumerate(modes(s,h,1)):
            by_chart[p].add(str(i))
    return dict(Counter("".join(sorted(v)) for v in by_chart.values()))

expected=a["probe"]["method_sets"]
for s in R:
    assert inverse([s],H)==expected["hour_missing"]
for h in H:
    assert inverse(R,[h])==expected["date_sum_missing"]
assert inverse(R,H)==expected["both_missing"]
assert sum(expected["both_missing"].values())==384
print("B1091 PASS | 20 bindings | 6912 stage probes | inverse sets under three omissions")
