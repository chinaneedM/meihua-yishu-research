"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/DIARY-FULL-CYCLE-AND-TWO-CALENDAR-DAYS-B1106.json"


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
year,jie,first = map(read,a["prior"])
d = first["diary"] + a["diary"]
assert len(d) == 25 and d[-1][1] == d[0][1] == "立春"
assert a["fields"] == first["fields"]
w = a["whole"]
for n,k,sex in a["month_starts"]:
    assert [k+"月"+sex+"朔"] == [pages["LC2",n]["scope"]]
assert [(k,z) for _,k,z in a["month_starts"]] == [(m[0],m[2]) for m in year["months"][7:]]
used = {r[0] for r in a["diary"]+a["month_starts"]}
assert len(used) == 18 and {n for k,n in fresh if k=="LC2"} == used
assert len({pages["LC2",n]["render_sha256"] for n in used}) == 18
for n in used:
    v = pages["LC2",n]
    assert re.fullmatch("[a-f0-9]{64}",v["render_sha256"])
    assert v["receipt_type"]=="catalog_plus_local_render_sha256" and v["crop_height"]>=440

B = "子丑寅卯辰巳午未申酉戌亥"
def mark(h):
    hour = 23 if h.startswith("夜子") else 2*B.index(h[0]) - int(h[1]=="初")
    return hour*4+"初一二三".index(h[2])


match, known, turns = [], [], []
for i,r in enumerate(d):
    n,t,m,j,g,z,k,note,ok = r
    cal = year["rows"][i]
    assert (t,m,j,g) == (cal[0],cal[1],cal[6],cal[3])
    if i >= 13:
        assert z+t+note in pages["LC2",n]["scope"]
    short,rem = z.replace("夜子初","夜子").split("刻")
    if k is None:
        assert not rem
    else:
        assert rem == "零 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四".split()[k]+"分"
    hour = (mark(short)+4)//8%12+1
    expected = mark(cal[4]+cal[5])
    assert ok == (mark(short) == expected) and hour == cal[11]
    if i < 24:
        if hour != cal[12]:
            turns.append(i)
        match.append(ok)
        if k is not None:
            known.append((i,ok,(mark(short)*15+k+7)//15==expected))
assert w["term_count"] == w["same_day_ganzhi"] == w["same_branch"] == len(match) == 24
assert w["same_mark"] == sum(match) == 20
assert [r[1] for r in d[:-1] if not r[8]] == w["disagreements"]
assert [r[1] for r in d[:-1] if r[6] is None] == w["no_minutes"]
assert turns == [r[0] for r in year["comparison"]["same_date_changed_hour"]] and len(turns)==w["different_from_mean"]
def counts(items):
    return [len(items), sum(v[1] for v in items), sum(v[2] for v in items)]


assert counts(known) == w["with_minute_floor_nearest"] == [20,17,5]
assert counts([v for v in known if v[0] not in (3,7)]) == w["exclude_provisional"] == [18,15,4]
for (t,n,phrase,paper),record in zip(a["disputed"],year["date_disputes"],strict=True):
    page,term,month,j,g,z,_,note,_ = d[record["index"]]
    assert (page,term,month,j)==(n,t,"十一",record["expected_day_for_branch"])
    assert phrase == {11:"十一",25:"二十五"}[j]+"日"+g+z+t+note
    assert record["paper"]==paper and record["printed_lunar"] in pages[paper,1]["scope"]
roll = a["rollover"]
assert roll["text"] == "二十六日辛酉巳初一刻十四分立春辛卯正月節"
assert d[-1][2:8] == ["十二",26,"辛酉","巳初一刻十四分",14,"辛卯正月節"]
assert roll["date"] in a["witnesses"]["SB0204"]["url"]
assert date.fromisoformat(roll["date"]) == date.fromisoformat(year["months"][-1][4]) + timedelta(days=25)
assert roll["newspaper"] == ["光緒十六年","十二月廿六日",6394]
assert {(v[0],v[1]) for v in roll["inputs"]} == {(3,12),(4,12),(3,1),(4,1)}
for y,m,j,h,out in roll["inputs"]+[roll["example"]]:
    s = y+m+j
    assert h == 6 and out == [(s-1)%8+1,(s+h-1)%8+1,(s+h-1)%6+1]
assert len(set(tuple(v[4]) for v in roll["inputs"])) == 4
assert roll["example"][4] == next(o for y,m,j,h,o in roll["inputs"] if (y,m)==(4,12))
print("B1106 OK: 24 shared branches, 4 quarter differences, 2 winter dates, 1 separate next spring")
