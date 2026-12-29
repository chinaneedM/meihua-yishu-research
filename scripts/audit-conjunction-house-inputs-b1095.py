"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/CONJUNCTION-CIVIL-DATE-AND-HOUSE-INPUTS-B1095.json"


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

prev = read(a["prior"][2])["calendar_rows"]
assert fresh == {("HKJan", 1)} and len(pages) == 5
assert [k for k, _ in a["text_sources"]] == [f"MH-S-{i}" for i in range(2723,2730)]
for k, locator in a["text_sources"]:
    assert source[k]["locator"] == locator and source[k]["audit"] == AUDIT
assert source["MH-S-2722"]["image_verified"]
dt = datetime.fromisoformat
day = timedelta(days=1)
minute = timedelta(minutes=1)
def gz(s):
    n = 46 + (date.fromisoformat(s)-date(2022,12,23)).days
    return "甲乙丙丁戊己庚辛壬癸"[n%10]+"子丑寅卯辰巳午未申酉戌亥"[n%12]

assert a["taiwan_anchor"] == [["2022-12-22","己酉",11,29],["2022-12-23","庚戌",12,1],["2022-12-24","辛亥",12,2]]
for s, g, _, _ in a["taiwan_anchor"]:
    assert gz(s) == g
dst = a["dst_hk"]
assert dst == {"1962":["1962-03-18","1962-11-04"], "1975":["1975-04-20","1975-10-19"],"none_since":1980}
for r in prev:
    s = r["date"]
    assert gz(s) == r["day"]
    if int(s[:4]) < dst["none_since"]:
        start, end = dst[s[:4]]
        assert s < start or s > end

def houses(md,h):
    m,d = md
    return tuple(((s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1)
                 for s in (3+m+d+k for k in (4,6,21)))

u,v,w,z = (12,1),(11,30),(11,29),(11,1)
assert [(r["m"],r["d"]) for r in a["house_inputs"]] == [u,v,w,z]
for h,name in ((7,"noon"),(10,"rooster")):
    for r in a["house_inputs"]:
        assert tuple(map(tuple,r[name])) == houses((r["m"],r["d"]),h)
    for j in range(3):
        assert len({houses(pair,h)[j] for pair in (u,v,w,z)}) == 4

def midnight(t):
    return datetime.combine(t.date(),datetime.min.time())

def inputs(t,p,q):
    # Both current and previous starts follow the selected convention.
    def civil(shift):
        start,month = (q,12) if t >= midnight(q)+shift*day else (p,11)
        return month,1+(t-midnight(start))//day-shift
    s,m = (q,12) if t >= q else (p,11)
    return civil(0),(m,1+(t-s)//day),civil(1),(m,1+(t.date()-s.date()).days)

assert len(a["rows"]) == 2
for i,r in enumerate(a["rows"]):
    p,q = dt(r["previous"]),dt(r["current"])
    assert [p,q] == [dt(t)-60*minute for t in r["jst"]]
    assert r["jst"] == [["2010-12-06T02:36","2011-01-04T18:03"],["2022-11-24T07:57","2022-12-23T19:17"]][i]
    assert r["hong_kong"] == [[None,2722],[2719,2719]][i]
    assert (midnight(q)-midnight(p))//day == 29
    t0 = midnight(q)
    assert str(t0.date()-day)==r["previous_last"]
    assert prev[i+4]["date"]==str(q.date()) and prev[i+4]["day"]==r["day"]
    assert prev[i+4]["minor_cold"]==r["minor_cold"]>str(q.date()+day)
    assert (t0+720*minute-p)//minute == 29*1440+[624,303][i]
    assert inputs(t0-minute,p,q)[0] == w
    assert inputs(t0+720*minute,p,q) == (u,v,w,v)
    assert inputs(t0+1021*minute,p,q) == (u,v,w,v)
    assert inputs(t0+1080*minute,p,q)[1] == [u,v][i]
    assert inputs(t0+1110*minute,p,q) == (u,u,w,u)
    count = [0,0,0]
    for t in range(2880):
        now = t0+t*minute
        A,B,C,D = inputs(now,p,q)
        hour = ((t+60)//120)%12+1
        assert A == (12,1+t//1440)
        assert C == (w if t<1440 else u)
        assert B == (w if now<p+29*day else v if now<q else u if now<q+day else (12,2))
        assert D == (v if now<q else A)
        # Same three-house chart iff same pair in this bounded experiment.
        states = {A,B,C,D}
        for j in range(3):
            assert len({houses(x,hour)[j] for x in states}) == len(states)
        if t<1440:
            assert A != C
            count[0 if B==C else 2 if B==A else 1] += 1
    assert count == r["blocks"] and sum(count)==1440
    assert inputs(t0+day+720*minute,p,q) == ((12,2),u,u,(12,2))
print("B1095 PASS | 2 x 2880 minutes | 4 day boundaries + 1 month-only control | 6 DST checks")
