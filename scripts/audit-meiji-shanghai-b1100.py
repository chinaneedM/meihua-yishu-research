"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/MEIJI-SHANGHAI-DATES-AND-THE-FOURTH-LINE-B1100.json"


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
assert fresh=={(k,n) for k,v in {"M23":[2,3,4,17,18],"JF":[2,3,4],"SB0211":[1],"SB0301":[1],"SB0331":[1]}.items() for n in v}
assert [r["id"] for r in a["entries"]]==["MH-LEX-0077","MH-LEX-0078"]
assert all(source[f"MH-S-{i}"]["audit"]==AUDIT for i in range(2758,2766))
assert a["parallel"]==[["1890-02-11","二月十一","閏十二月廿二","正月廿二"],["1890-03-01","三月一","正月十一","二月十一"],["1890-03-31","三月三十一","二月十一","閏二月十一"]]
d=list(map(date.fromisoformat,a["same_addends"]))
assert [str(t) for t in d]==[r[0] for r in a["parallel"]]
assert [(t-d[0]).days for t in d]==[0,18,48]
assert [(x-date.fromisoformat(s)).days+1 for x,s in zip(d,["1890-01-21","1890-02-19","1890-03-21"])]==[22,11,11]
def cast(x,h):
    s=sum(x)
    return [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]
rows=a["calendar_choices"]
assert [r["ymd"] for r in rows]==[[3,2,11],[3,12,22],[2,12,22],[3,13,22],[2,13,22],[3,1,22],[3,3,11]]
for r in rows:
    assert cast(r["ymd"],6)==r["computed"]
for h in range(1,13):
    charts=[cast(r["ymd"],h) for r in rows]
    assert charts[1]==charts[4] and len(set(map(tuple,charts)))==6
    assert charts[0]!=charts[6]
x=a["printed"]
assert x["input"]==read(a["prior"][0])["calculation"]["cases"][2]["inputs"]
assert x["input"]==[3,2,11,6] and rows[0]["computed"]==[8,6,4]
assert x["transcribed"]==["六四","九四"]
bits=["111","110","101","100","011","010","001","000"]
def vals(k):
    return (bits.index("".join(map(str,k[3:])))+1,bits.index("".join(map(str,k[:3])))+1)
b=x["before_bottom_up"]
assert vals(b)==(8,6) and b[3]==0
changed=b.copy()
changed[3]^=1
assert changed==x["after_bottom_up"] and vals(changed)==(4,6) and changed[3]==1
assert x["upper_role"]=="用" and x["lower_role"]=="體"
print("B1100 PASS | 3 civil dates | 2 regional calendars | 7 input controls | Shi 6.4 to Xie 9.4")
