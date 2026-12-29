"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/FIXED-CALENDAR-CHOICE-AND-THE-GRADUAL-HEXAGRAM-B1099.json"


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

from collections import Counter,defaultdict
from datetime import datetime,timedelta,date
assert fresh=={("ZY",46)} and len(pages)==9
assert all(source[f"MH-S-{n}"]["audit"]==AUDIT for n in range(2752,2758))
assert source["MH-S-2757"]["access_level"]=="composite_preview"
assert [e["id"] for e in a["entries"]]==["MH-LEX-0075","MH-LEX-0076"]
dt=datetime.fromisoformat
m=list(map(dt,a["markers_hutime"]))
assert [t.day for t in m]==[28,27,28,27]
prev=read(a["prior"][-1])
ut=[dt(t) for n,t in prev["ut_with_guards"] if 408<=n<=411]
times=[t+timedelta(hours=9) for t in ut]
assert len(ut)==4 and [(x-y).total_seconds()//60 for x,y in zip(m,times)]==[0,1,0,1]
assert [t.date() for t in times]==[t.date() for t in m]
def lunar(d):
    k=max(i for i,t in enumerate(m) if t.date()<=d)
    return k+1,(d-m[k].date()).days+1
x=dt(a["example"])
assert (x.month,x.day,x.hour)==(3,15,19)
assert lunar(x.date())==(2,17)
d=date.fromisoformat(a["same_label"])
assert d==date(1922,4,11) and lunar(d)==(3,15)
assert a["fixed_year"]==11
def cast(month,day,h):
    s=11+month+day
    return [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]
charts=[r["computed"] for r in a["rows"]]
assert charts==[[5,7,3],[5,8,4],[6,8,4],[6,1,5]]
for i,r in enumerate(a["rows"]):
    assert (r["status"]=="printed_example")== (i==0)
    assert cast(r["m"],r["d"],r["h"])==charts[i]
for i,r in enumerate(read(a["prior"][0])["calculation"]["cases"][:2]):
    assert r["primary"]+[r["moving"]]==charts[i]
assert charts[1][1:]==charts[2][1:] and charts[1][0]!=charts[2][0]
days=[date(1922,1,1)+timedelta(days=i) for i in range(365)]
hits=[(t,h) for t in days for h in range(1,13) if cast(t.month,t.day,h)==charts[0]]
inv=a["inverse"]
assert inv["slots"]==len(days)*12 and len(hits)==inv["hits"]==26
assert dict(Counter(str(h) for t,h in hits))==inv["hours"]
sums=defaultdict(set)
for t,h in hits:
    sums[str(h)].add(t.month+t.day)
assert {k:sorted(v) for k,v in sums.items()}==inv["month_day_sums"]
assert [h for t,h in hits if t==x.date()]==inv["at_march_fifteenth"]==[10]
assert cast(*lunar(d),10)==charts[0] and d!=x.date()
assert all(dt(t).date()!=x.date() for t in prev["changed"])
print("B1099 PASS | 4 clock-calendar pairs | 4380 slots, 26 matches | dated example unique hour")
