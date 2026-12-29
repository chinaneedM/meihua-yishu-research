"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/DIARY-THIRTEEN-TERMS-AND-THREE-YEAR-CONTROLS-B1105.json"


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

first, annual, jie = map(read,a["prior"])
D, rows = a["diary"], annual["rows"]
T, B = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
cycle = [T[i%10]+B[i%12] for i in range(60)]
def mark(x):
    hour = 23 if x[:2] == "夜子" else B.index(x[0])*2 - int(x[1] == "初")
    return hour*4+"初一二三".index(x[2])


def residual(x,y):
    distance = (cycle.index(y[:2])-cycle.index(x[:2])-365)*96+mark(y[2:])-mark(x[2:])
    return (distance+2880)%5760-2880


def readtime(s):
    label, tail = s.replace("夜子初","夜子").split("刻")
    return label, (None if not tail else ["零","一","二","三","四","五","六","七","八","九","十","十一","十二","十三","十四"].index(tail[:-1]))


c, ctrl = a["comparison"], a["controls"]
assert len(D) == c["term_count"] == 13
assert {n for w,n in pages if w == "LCM"} >= {r[0] for r in D}
for n in [243,245]:
    page = pages["ZYF",n]
    assert page["receipt_type"] == "original_pdf_plus_local_render_sha256"
    assert re.fullmatch("[a-f0-9]{64}",page["render_sha256"])
assert a["witnesses"]["ZYF"]["sha256"] == first["appendix_scope"]["sha256"]
assert D[12][0]==191 and D[12][5] in jie["diary"]["record"]
match, month_diff, available = [], [], {}
for i,(page,term,month,day,gz,time,part,note,agrees) in enumerate(D):
    assert [term,month,str(day),gz] == rows[i][:4]
    assert note == "正二三四五六七"[i//2]+"月"+"節中"[i%2]
    if note[0] != month[-1]:
        month_diff.append(i)
    label,remainder = readtime(time)
    assert remainder == part and label[-1] in "初一二三"
    m = mark(label)
    expected = mark("".join(rows[i][4:6]))
    assert ((m+4)//8)%12 == ((expected+4)//8)%12
    assert agrees == (m==expected)
    match.append(agrees)
    if part is not None:
        available[page] = (m == expected, (m*15+part+7)//15 == expected)
assert c["different_month_number"] == month_diff == [4,6,8,10,12]
assert c["different_quarter"] == [i for i,v in enumerate(match) if not v] == [2,4]
assert sum(match) == c["match_at_mark"] and c["same_branch"] == len(D)
def counts(data):
    return [len(data),sum(r[0] for r in data),sum(r[1] for r in data)]
assert counts(list(available.values())) == [c["known_or_provisional"],c["floor_matches"],c["nearest_matches"]] == [12,10,4]
assert counts([v for k,v in available.items() if k not in c["excluding_uncertain_minutes"]]) == c["secure_subset"] == [10,8,3]
assert D[11][6] is None and D[11][5].endswith("刻")
before,after = ctrl["previous"],ctrl["following"]
middle = ["".join(r[3:6]) for r in rows[:24]]
assert after[0] == "".join(rows[24][3:6])
diff = [[residual(l,m),residual(m,r)] for l,m,r in zip(before,middle,after,strict=True)]
assert diff == ctrl["quarter_differences"]
assert Counter(str(d) for row in diff for d in row) == ctrl["counts"]
assert [i for i,pair in enumerate(diff) if set(pair)-{23,24}] == [2,3]
for i,x,expected in ctrl["hypothetical"]:
    assert x == D[i][4]+readtime(D[i][5])[0]
    assert [residual(before[i],x),residual(x,after[i])] == expected
    assert set(expected) <= {23,24} and sum(diff[i]) == sum(expected)
assert sum(diff[3]) == 45 < 46
for term,i,begin,end,t,branch in a["interior_checks"]:
    assert term == D[i][1] and begin == 15*mark(middle[i][2:])
    assert end == 15*mark(readtime(D[i][5])[0])+D[i][6]
    assert begin+15 <= t < end and {(k+60)//120%12+1 for k in (begin,t,end)} == {branch}
print("B1105 OK: 13 diary entries, 12 minute readings, 2 quarter disagreements, 48 annual comparisons")
