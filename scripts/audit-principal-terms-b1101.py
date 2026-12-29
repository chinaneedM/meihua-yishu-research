"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PRINCIPAL-TERMS-AND-TWO-LEAP-MONTH-LABELS-B1101.json"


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

from datetime import date, datetime, timedelta
assert len(fresh)==7 and len(pages)==10
assert all(source[f"MH-S-{n}"]["audit"]==AUDIT for n in range(2766,2778))
dt=datetime.fromisoformat
D=date.fromisoformat
day=timedelta(days=1)
def secs(s):
    return timedelta(seconds=s)
moons=list(map(dt,a["moons_japan"]))
terms=list(map(dt,a["solar_japan"]))
assert terms==list(map(dt,["1890-01-20T10:28","1890-02-19T00:59","1890-03-21T00:41","1890-04-20T12:35"]))
extra=a["modern"]
assert extra["term_row"]==1890-(-3501)
assert [i for i,code,t in extra["ut1_plus8"]]==[2,4,6,8]
for (i,code,t),orig in zip(extra["ut1_plus8"],terms):
    idx,minute=divmod(code,1441)
    assert dt(t)==dt("1889-12-31")+timedelta(days=idx,minutes=minute)
    assert dt(t)+timedelta(hours=1)==orig
c=a["comparison"]
assert [(x-dt(y)-secs(9*3600)).total_seconds()/60 for x,y in zip(moons,c["ut_moons"])]==c["difference_minutes"]==[0,0,-1,0]
assert (dt(c["equinox_ut"])+secs(9*3600)).replace(second=0)==terms[2]
dates=list(map(D,a["lunar_labels"]["starts"]))
assert [t.date() for t in moons]==dates
assert [(y-x).days for x,y in zip(dates,dates[1:])]==a["lunar_labels"]["sizes"]==[29,30,29]
assert dates[0]+day*21==date(1890,2,11)
assert a["lunar_labels"]["japan"][:3]==["閏十二月","正月","二月"]
assert a["lunar_labels"]["shanghai"]==["正月","二月","閏二月","三月"]
for t,g,_ in a["chronicle"]:
    n=(D(t)-date(2022,12,23)).days+46
    assert "甲乙丙丁戊己庚辛壬癸"[n%10]+"子丑寅卯辰巳午未申酉戌亥"[n%12]==g

def alloc(seconds,by_day=True):
    use=lambda t:(t-secs(seconds)).date() if by_day else t-secs(seconds)
    m=[use(x) for x in moons]
    q=[use(x) for x in terms]
    if by_day:
        assert m==dates
    return [sum(lo<=t<hi for t in q) for lo,hi in zip(m,m[1:])]

s=a["scenario"]
assert s["shift_seconds"]==[0,3600,(135*60-116*60-23)*4]
assert [alloc(t) for t in s["shift_seconds"]]==[[0,1,1],[1,1,0],[1,1,0]]
for sec in range(75*60+1):
    expected=[0,1,1] if sec<=41*60 else [0,2,0] if sec<=59*60 else [1,1,0]
    assert alloc(sec)==expected
    assert alloc(sec,False)==[1,1,0]
    if sec%60==0:
        assert [v for lo,hi,v in s["minute_sweep"] if lo<=sec//60<=hi]==[expected]
assert (terms[1]-secs(3600)).day==18 and (terms[1]-secs(3540)).day==19
assert (terms[1]-secs(4468)).isoformat()=="1890-02-18T23:44:32"
assert (terms[2]-secs(4468)).isoformat()=="1890-03-20T23:26:32"
assert [t.date() for t in terms[1:3]]==dates[1:3]
assert all(q<p for q,p in zip(terms[1:3],moons[1:3]))

assert a["lunar_labels"]["japan"][-1]=="三月"
k=a["casts"]
assert [D(k["start"]),D(k["end"])]==[dates[0],dates[-1]]
assert k["days"]==(dates[-1]-dates[0]).days==88
assert k["total"]==k["days"]*k["hours"]==1056
def cast(m,d,h):
    x=k["year"]+m+d
    return ((x-1)%8,(x+h-1)%8,(x+h-1)%6)
assert k["japan"]==[12,1,2] and k["shanghai_repeat"]==[1,2,2] and k["shanghai_advance"]==[1,2,3]
for mode in ["repeat","advance"]:
    hits=0
    for j in range(k["days"]):
        t=dates[0]+j*day
        i=max(n for n,x in enumerate(dates) if x<=t)
        d=(t-dates[i]).days+1
        for h in range(1,13):
            eq=cast(k["japan"][i],d,h)==cast(k["shanghai_"+mode][i],d,h)
            assert eq==(mode=="repeat" and i==2)
            hits+=eq
    assert hits==k["matching_"+mode]
print("B1101 PASS | 4501 clock offsets | 4 moons, 4 terms | 88 dates x 12 hours | 348 / 0 matches")
