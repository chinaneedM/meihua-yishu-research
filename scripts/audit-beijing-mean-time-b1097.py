"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/BEIJING-MEAN-TIME-AND-THE-1916-NEW-YEAR-B1097.json"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


a = read(AUDIT)
idx = {e["id"]: e for e in read("docs/philology/TERM-OCCURRENCE-INDEX-R1.json")["entries"]}
source = {e["id"]: e for e in read("docs/SOURCE-REGISTRY-R1.json")["sources"]}
pages = {(v["witness"], v["pdf_page"]): v for v in a["views"]}
assert len(pages) == len(a["views"])
for (k, n), v in pages.items():
    w = a["witnesses"][k]
    assert v["zero_based"] == n - 1 and 1 <= n <= (w["pdf_pages"] or w["verified_through"])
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

from datetime import date, datetime, timedelta

assert len(fresh)==len(pages)==12
assert set(pages)=={(k,n) for k,nn in {"CX16":[1,2,5,6],"SB15":[11],"SB16":[1],"L160":[3,4],"ZY":[2,34,249],"HK16":[1]}.items() for n in nn}
assert all(source[f"MH-S-{n}"]["audit"]==AUDIT for n in range(2738,2746))
assert not source["MH-S-2740"]["image_verified"]
assert a["witnesses"]["CX16"]["pdf_pages"] is None
assert [x["id"] for x in a["entries"]]==["MH-LEX-0071","MH-LEX-0072","MH-LEX-0073"]
assert a["phases_ut"]==["1916-01-05T04:45","1916-02-03T16:05","1916-03-04T03:57"]
phase=list(map(datetime.fromisoformat,a["phases_ut"]))
day=timedelta(days=1)
def civil(x):
    return date.fromisoformat(x)
for z,(degree,minute) in zip(a["meridians"],[(116,23),(120,0)]):
    off=(degree*60+minute)*4
    assert off==z["seconds"]
    loc=[d+timedelta(seconds=off) for d in phase]
    assert [str(t.date()) for t in loc]==z["dates"]
    assert [(y.date()-x.date()).days for x,y in zip(loc,loc[1:])]==z["lengths"]
    assert (loc[1]+timedelta(seconds=30)).isoformat(timespec="minutes")==z["february_minute"]
    for error in (-60,60):
        assert (loc[1]+timedelta(seconds=error)).date()==loc[1].date()

u,v=a["meridians"]
assert v["seconds"]-u["seconds"]==868
assert u["lengths"]==[29,30] and v["lengths"]==[30,29]
pub=a["published"]
d=civil(pub["first"])
assert d==civil(u["dates"][1])==date(1916,2,3)
assert civil(v["dates"][1])==d+day<civil(pub["spring"])==date(1916,2,5)
assert civil(pub["shanghai"][0])-day*(pub["shanghai"][1]-1)==d

def ymd(t,z,spring=False):
    assert t<civil(pub["spring"])
    start=civil(z["dates"][1])
    if t<start:
        return (4,12,(t-civil(z["dates"][0])).days+1)
    return (4 if spring else 5,1,1+(t-start).days)

def chart(x,h):
    s=sum(x)
    return [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]
seen=set()
for dd in (-1,0,1):
    for z in (u,v):
        for spring in (True,False):
            x=ymd(d+dd*day,z,spring)
            seen.add(x)
            if dd<1:
                # Zi at 23, compare looking up the printed day and its successor.
                assert chart(x,1)!=chart(ymd(d+(dd+1)*day,z,spring),1)
assert seen==set(tuple(r["ymd"]) for r in a["controls"])
for r in a["controls"]:
    assert chart(r["ymd"],1)==r["zi"] and chart(r["ymd"],7)==r["wu"]
for h in range(1,13):
    assert len({tuple(chart(x,h)) for x in seen})==5
    assert chart(ymd(d+day,u,True),h)==chart(ymd(d+day,v),h)
    l,r=chart(ymd(d,u,True),h),chart(ymd(d,v),h)
    assert l[:2]==r[:2] and l[2]!=r[2]
assert ymd(d,u)==(5,1,1) and ymd(d,v)==(4,12,30)
assert ymd(d+day,u,True)==(4,1,2)
print("B1097 PASS | 3 phase dates | 2 longitudes | 6 input triples | 12 hours | 3 terms")
