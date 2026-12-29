"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/MIDNIGHT-PROJECTION-AND-REMOTE-CASTING-B1096.json"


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
from datetime import datetime, timedelta

assert len(fresh)==len(pages)==3
for n in range(2730,2738):
    assert source[f"MH-S-{n}"]["audit"]==AUDIT
assert source["MH-S-2735"]["access_level"]=="search_index_only"
assert not any(source[f"MH-S-{n}"]["image_verified"] for n in range(2733,2738))
dt=datetime.fromisoformat
hour=timedelta(hours=1)
day=24*hour
marks=a["markers"]
assert [r["lunar"] for r in marks]==[4,5,6]
assert [r["hk"] for r in marks]==["2013-05-10T08:28","2013-06-08T23:56","2013-07-08T15:14"]
for r in marks:
    assert dt(r["utc"])+9*hour == dt(r["hk"])+hour == dt(r["east9"]) == dt(r["korea_index"])
for z,lens in (("hk",[29,30]),("east9",[30,29])):
    dates=[dt(r[z]).date() for r in marks]
    assert [(y-x).days for x,y in zip(dates,dates[1:])] == a["civil_lengths"][z] == lens
    assert dt(a["terms"][z][0]) < dt(marks[1][z]) < dt(a["terms"][z][1])
for x,y in zip(a["terms"]["hk"],a["terms"]["east9"]):
    assert dt(x)+hour == dt(y)
assert a["terms"]["hk"]==["2013-06-05T20:23","2013-07-07T06:35"]
win=a["window"]
start,end=map(dt,(win["start"],win["end_exclusive"]))
assert (start.date(),end.date())==tuple(dt(r["hk"]).date() for r in marks[1:])
assert end-start==720*hour and win["year_branch"]==(2013-1984)%12+1==6
def inputs(t,z,late):
    d=t.date()+day*int(late and t.hour==23)
    r=next(r for r in reversed(marks) if dt(r[z]).date()<=d)
    return [r["lunar"],(d-dt(r[z]).date()).days+1,(t.hour+1)//2%12+1]
def chart(x):
    m,d,h=x
    s=win["year_branch"]+m+d
    return [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]

for iso,l,r,x,y in a["examples"]:
    assert inputs(dt(iso),"hk",False)==l and inputs(dt(iso)+hour,"east9",False)==r
    assert chart(l)==x and chart(r)==y
for label,offset in (("instant",hour),("clock",0*hour)):
    for late in (0,23):
        hist=Counter()
        equal=[]
        for i in range(720):
            t=start+i*hour
            x,y=inputs(t,"hk",late),inputs(t+offset,"east9",late)
            mask="".join(str(int(a==b)) for a,b in zip(chart(x),chart(y)))
            hist[mask]+=1
            assert (mask=="111") == (x==y)
            if mask=="111":
                equal.append(i)
            if label=="instant" and not late:
                assert (mask=="011") == (i>=24 and i%24 in range(0,22,2))
                assert (mask=="001") == (i>=24 and i%24==22)
                if mask=="011":
                    assert x[0]==y[0] and x[1]==y[1]+1 and x[2]+1==y[2]
        assert equal == ([719] if late else list(range(23,719,24)) if label=="instant" else [])
        assert dict(hist)==a["equality_hours"][f"{label}_{late}"]
print("B1096 PASS | 3 paired moons | 4 x 720 hourly comparisons | 29 full + 319 lower and line only")
