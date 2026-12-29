"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/SIXTH-MONTH-AND-SEVENTH-MONTH-JIE-B1104.json"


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

from datetime import date, timedelta

season, _, year = map(read, a["prior"])
d = a["diary"]
r = year["rows"][12]
assert r[:7] == ["立秋","六","22","庚申","夜子","一",22]
assert d["start"] == [169,6,1,"己亥"]
june = year["months"][6]
assert june[:3] == ["六",30,"己亥"]
start = date.fromisoformat(june[4])
assert start.isoformat() == "1890-07-17"
T, B = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
def ganzhi(i):
    return T[i%10] + B[i%12]


for n, day, sex in d["entries"]:
    assert sex == ganzhi(35+day-1) and sex in pages["LCM",n]["scope"]
assert [a0[1] for a0 in d["entries"]] == [21,22,23]
assert d["record"].startswith("二十二日庚申") and d["record"].endswith("立秋七月節")
assert year["months"][5][:3] == ["五",30,"己巳"]
assert [ganzhi(5+n-1) for n in range(20,23)] == [d["companion"]["preceding"],year["rows"][10][3],d["companion"]["following"]]
assert d["companion"]["record"].endswith("小暑六月節")
for k, day, month, lunar in a["mastheads"]:
    assert (k,1) in fresh and day in a["witnesses"][k]["url"]
    assert f"{month}月{lunar}日" in pages[k,1]["scope"]
    assert date.fromisoformat(day) == start+timedelta(days=lunar-1+(month==7)*30)
assert [(m,j) for _,_,m,j in a["mastheads"]] == [(6,22),(6,23),(6,30),(7,1)]
assert date.fromisoformat(a["mastheads"][-1][1])-date.fromisoformat(r[9][:10]) == timedelta(days=9)
assert a["parallel"] == [[year["rows"][i][0],1+i//2,"節中"[i%2]] for i in range(10,14)]
assert d["minute"] == 23*60+15+6 and d["within_quarter"] == 6
assert [c[1] for c in a["times"]] == [d["minute"]*60,1395*60,1395*60+r[10]]
for _,sec,b in a["times"]:
    assert ((sec+3600)//7200)%12+1 == b
assert [q[2] for q in a["times"]] == [1,1,12]
expect = {}
for m,day,h,out in a["test_inputs"]:
    u = 3+m+day
    assert out == [(u-1)%8+1,(u+h-1)%8+1,(u+h-1)%6+1]
    expect[m,day,h] = out
assert set(expect) == {(m,x,h) for m in (6,7) for x in (22,23) for h in (1,12)}
assert [expect[tuple(key)] for key in a["key_pair"]] == [[8,1,3]]*2
assert expect[6,22,1] == [7,8,2] and expect[6,22,12] == [7,3,1]
assert [t[1] for t in a["ref_branches"]] == list("未申申酉")
for _,b,strong,weak in a["ref_branches"]:
    assert [[s,w] for group,s,w in season["order"] if b in group] == [[strong,weak]]
print("B1104 OK: 3 consecutive entries, 4 mastheads, jie not equal to civil month, 2 equal casts")
