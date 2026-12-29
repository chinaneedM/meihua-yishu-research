"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/NOVEMBER-NEW-MOONS-AND-ALMANAC-DATES-B1098.json"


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
from datetime import date,datetime,timedelta

assert fresh==set(pages) and len(pages)==10
assert [e["id"] for e in a["entries"]]==["MH-LEX-0074"]
assert all(source[f"MH-S-{i}"]["audit"]==AUDIT for i in range(2746,2752))
cat=a["ut_with_guards"]
assert len(cat)==212 and cat[0]==[224,"1911-12-20T15:40"] and cat[-1]==[532,"1929-01-11T00:28"]
assert all(x[0]<y[0] for x,y in zip(cat,cat[1:]))
dt=datetime.fromisoformat
moons=[dt(r[1]) for r in cat]
gaps=[(y-x).total_seconds()/60 for x,y in zip(moons,moons[1:])]
assert all(29*1440<t<30*1440 for t in gaps)
raw=moons[1:-1]
assert len(raw)==210
assert [sum(t.year==y for t in raw) for y in range(1912,1929)]==[12,13,12,12,13,12,12,13,12,13,12,12,13,12,12,13,12]
day=timedelta(days=1)
old,new=(116*60+23)*4,120*240
def local(t,off):
    return t+timedelta(seconds=off)
def rounded(t,off):
    return (local(t,off)+timedelta(seconds=30)).strftime("%H:%M")
def changed(t):
    return local(t,old).date()!=local(t,new).date()

for off in (0,old,new):
    assert [t for t in moons if 1912<=local(t,off).year<=1928]==raw
    for m in (11,12):
        assert Counter(local(t,off).year for t in raw if local(t,off).month==m)==Counter(range(1912,1929))
low,high=86400-new,86400-old
assert [low,high]==a["criterion_seconds"]==[57600,58468]
for t in raw:
    assert changed(t)==(low<=t.hour*3600+t.minute*60<high)
    for s in (-60,60):
        assert all(local(t,z+s).date()==local(t,z).date() for z in (old,new))
assert [t.isoformat(timespec="minutes") for t in raw if changed(t)]==a["changed"]==[
    "1914-11-17T16:02","1916-02-03T16:05","1920-11-10T16:05"]
assert read(a["prior"][-1])["phases_ut"][1]==a["changed"][1]

def cast(y,m,d,h):
    s=y+m+d
    return [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]

assert len(a["pairs"])==2
for i,r in enumerate(a["pairs"]):
    y=r["year"]
    assert r["y"]==(y-1984)%12+1==[3,9][i]
    d=list(map(date.fromisoformat,r["calendar"]))
    p=next(j for j,t in enumerate(raw) if t.year==y and t.month==11)
    assert [local(t,old).date() for t in raw[p-1:p+3]]==d
    assert [local(t,new).date() for t in raw[p-1:p+3]]==[d[0],d[1]+day,d[2],d[3]]
    assert [d[1]-d[0],d[2]-d[1]]==[29*day,30*day]
    assert [rounded(raw[p],z) for z in (old,new)]==r["meridian_minutes"]
    assert [rounded(raw[p+1],z) for z in (old,new)]==r["december_minutes"]
    assert r["papers"]==[[15006,15007],[17144,17145]][i]
    for j,no in enumerate(r["papers"]):
        k=f"SB{y%100}{j+1}"
        assert str(no) in pages[k,1]["scope"] and str(d[1]+j*day) in pages[k,1]["scope"]
    for h in range(1,13):
        c=[cast(r["y"],m,n,h) for m,n in ((10,1),(9,30),(10,2))]
        assert c[2]==cast(r["y"],11,1,h)
        assert all(x!=y2 for x,y2 in zip(c[0],c[1]))
        if h==7:
            assert c==r["noon"]
print("B1098 PASS | 210 UT new moons + 2 guards | 3 dates differ | 4 mastheads | 24 paired casts")
