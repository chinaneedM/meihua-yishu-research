"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/TIGER-YEAR-TWELFTH-MONTH-AND-THREE-HOUSES-B1094.json"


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

from datetime import date
from itertools import product

series=a["calendar_rows"]
assert len(series)==6
assert fresh=={("HK"+str(y+k),1) for y,k in product(range(1962,2023,12),(0,1))}
assert len(pages)==16
assert all(source[f"MH-S-{i}"]["audit"]==AUDIT for i in range(2707,2722))
anchor=date(2022,12,23)
def ganzhi(n):
    return "甲乙丙丁戊己庚辛壬癸"[n%10]+"子丑寅卯辰巳午未申酉戌亥"[n%12]

def jdn(d):
    z=(14-d.month)//12
    y,m=d.year+4800-z,d.month+12*z-3
    return d.day+(153*m+2)//5+365*y+y//4-y//100+y//400-32045

assert ganzhi(46)=="庚戌"
assert ganzhi(46+(date(2023,1,5)-anchor).days)=="癸亥"
def chart(m,c):
    s=3+m+1+c
    return [(s-1)%8+1,(s+6)%8+1,(s+6)%6+1]

model=a["models"]
for m in (11,12):
    assert [chart(m,c) for c in (4,6,21)]==model[str(m)]
for year,r in zip(range(1962,2023,12),series):
    assert r["label"]==ganzhi(year-1984)
    d,lo,e,hi=[date.fromisoformat(r[k]) for k in ("date","major_snow","minor_cold","spring")]
    assert lo==date(year,12,7) and hi==date(year+1,2,4)
    assert lo<d<hi and d!=e and (d-e).days==r["offset"]
    assert r["sources"]==["HK"+str(year),"HK"+str(year+1)]
    assert ganzhi(46+(d-anchor).days)==ganzhi(59+jdn(d)-jdn(date(2023,1,5)))==r["day"]
    branch="子" if d<e else "丑"
    assert r["term_branch"]==branch
    water=lambda z:"旺" if z in "亥子" else ("衰" if z in "辰戌丑未" else "未列")
    assert r["term_water"]==water(branch) and r["day_water"]==water(r["day"][1])
    assert (chart(11 if d<e else 12,6)==[6,5,5])==(d>e)
assert [r["offset"] for r in series]==[-10,6,-6,11,-2,-13]
assert sum(r["offset"]<0 for r in series)==4
assert sum({r["day_water"],r["term_water"]}=={"旺","衰"} for r in series)==2
assert series[0]["label"]==series[-1]["label"] and series[0]["day_water"]!=series[-1]["day_water"]
print("B1094 PASS | 12 calendar pages | two daily anchors | 6 tiger years | 3 house charts")
