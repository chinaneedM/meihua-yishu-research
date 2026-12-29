"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/YEAR-OF-QUARTER-HOURS-AND-TWO-DATE-CONFLICTS-B1103.json"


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

T, B = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
def gz(n):
    return T[n % 10] + B[n % 12]


def cast(m, d, h):
    u = 3 + m + d
    return [(u-1)%8+1, (u+h-1)%8+1, (u+h-1)%6+1]


months = a["months"]
start = date(1890, 1, 21)
assert read(a["prior"][0])["chronicle"][0][:2] == [str(start), gz(38)]
sequence = "正 二 閏二 三 四 五 六 七 八 九 十 十一 十二".split()
assert [m[0] for m in months] == sequence
offsets = {}
offset = 0
for name, length, first, branches, label in months:
    assert length in (29, 30)
    assert str(start + timedelta(days=offset)) == label and first == gz(38+offset)
    assert branches == "".join(gz(38+offset+d)[1] for d in [20,10,0])
    offsets[name] = (offset,length)
    offset += length
assert offset == 384
rows = a["rows"]
assert [r[0] for r in rows] == "立春 雨水 驚蟄 春分 清明 穀雨 立夏 小滿 芒種 夏至 小暑 大暑 立秋 處暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至 小寒 大寒 立春".split()
errors, shifts, pairs = [], [], []
for i, (term, name, written, day, half, quarter, inferred, index, md, stamp, delta, h, projected) in enumerate(rows):
    o, length = offsets[name]
    assert [d for d in range(1,length+1) if gz(38+o+d-1)==day] == [inferred]
    if str(inferred) != written:
        errors.append(i)
    base = 1890 if i < 21 else 1891
    assert index == (3+i) % 24
    nd, minute = divmod(md,1441)
    assert minute < 1440
    clock = datetime(base-1,12,31) + timedelta(days=nd, minutes=minute)
    assert clock.isoformat(timespec="minutes") == stamp
    assert clock.date() == start + timedelta(days=o+inferred-1)
    hr = 23 if half == "夜子" else 2 * B.index(half[0]) - (half[1]=="初")
    mark = hr*3600 + "初一二三".index(quarter)*900
    secs = minute*60 - (120*60-116*60-23)*4
    assert 0 <= secs < 86400 and secs-mark == delta
    assert h == ((mark+3600)//7200)%12+1 == (((mark+899)+3600)//7200)%12+1
    assert projected == ((secs+3600)//7200)%12+1
    if i < 24:
        shifts.append(delta)
        if h != projected:
            m = sequence.index(name)  # all eight after the intercalation
            assert m >= 3
            left, right = cast(m,inferred,h), cast(m,inferred,projected)
            assert left[0] == right[0] and left[1] != right[1] and left[2] != right[2]
            pairs.append([i,left,right])
assert errors == [21,22] and rows[21][2:4] == ["12","丁丑"] and rows[22][2:4] == ["廿丑","辛卯"]
assert gz(38+offsets["十一"][0]+11) == a["date_disputes"][0]["expected_branch_for_printed"] == "戊寅"
papers = a["paper_checks"].copy()
for dispute in a["date_disputes"]:
    i = dispute["index"]
    assert rows[i][6] == dispute["expected_day_for_branch"] and rows[i][9][:10] == dispute["date"]
    assert dispute["printed"] == ["十二丁丑","廿丑辛卯"][i-21]
    assert dispute["printed_lunar"] in pages[dispute["paper"],1]["scope"]
    papers.append([dispute["paper"],dispute["date"],rows[i][6],dispute["issue"]])
assert sorted(z[2] for z in papers) == [10,11,12,24,25,26]
for k, day, lunar, issue in papers:
    assert day in a["witnesses"][k]["url"] and (k,1) in fresh
    assert issue-6350 == (date.fromisoformat(day)-date(1890,12,22)).days == lunar-11
for i, jp, err in a["modern"]["japan"]:
    assert datetime.fromisoformat(jp) == datetime.fromisoformat(rows[i][9]) + timedelta(minutes=60+err)
assert [k[2] for k in a["modern"]["japan"]] == [0,0,0,0,-1,-1,0]
assert a["modern"]["blobs"] == read(a["prior"][0])["modern"]["blobs"]
c = a["comparison"]
assert len(shifts) == c["n"] == 24
assert c["floor_ok"] == [i for i,x in enumerate(shifts) if 0 <= x < 900]
assert c["nearest_ok"] == [i for i,x in enumerate(shifts) if abs(x) < 450]
assert len(c["floor_ok"]) == len(c["nearest_ok"]) == 8 and c["floor_ok"] != c["nearest_ok"]
assert c["span_seconds"] == max(shifts)-min(shifts) == 7140
shifts.pop(2)
assert c["span_excluding_jingzhe"] == max(shifts)-min(shifts) == 4860 > 900+60
assert c["same_date_changed_hour"] == pairs and len(pairs) == 8
assert c["winter_matrix"] == [[d,h,cast(11,d,h)] for d in (11,12) for h in (3,4)]
print("B1103 OK: 25 cells, 2 day conflicts, 6 mastheads, 7 printed controls, 8 branch changes")
