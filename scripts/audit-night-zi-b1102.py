"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/NIGHT-ZI-AND-MINUTES-IN-TWO-ALMANACS-B1102.json"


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

def minute(label):
    m = re.fullmatch(r"夜?([子丑寅卯辰巳午未申酉戌亥])([初正])([初一二三])刻([一二三四五六七八九十]+)分", label)
    branch, half, quarter, rem = m.groups()
    hour = (2 * "子丑寅卯辰巳午未申酉戌亥".index(branch) - int(half == "初")) % 24
    assert (hour == 23) == label.startswith("夜")
    value = "零一二三四五六七八九十".index(rem[-1]) + 10 * (len(rem) == 2)
    assert 0 <= value < 15
    return hour * 60 + "初一二三".index(quarter) * 15 + value


q = a["q64"]
assert {("Q64", 6), ("Q64", 11)} <= pages.keys() - fresh
assert q["quarter_minutes"] == 15 and q["places"] == ["盛京", "三姓"]
shifts = [minute(y) - minute(x) for _, x, y in q["controls"]]
assert shifts == [24] * 3
_, left, right = q["held_out"]
assert left[:2] == [3, 19] and right[:2] == [3, 20]
reverse = minute(right[2]) + 1440 - shifts[0]
assert reverse == minute(left[2]) == 23 * 60 + 39
assert (reverse - 23 * 60 - 9) // 15 == q["predicted_quarter"] == 2
assert minute(right[2]) == 3
y, m, h = q["cast_fixed_year_month_hour"]
assert (y, m, h) == (9, 3, 1)


def cast(day):
    total = y + m + day
    return [(total - 1) % 8 + 1, (total + h - 1) % 8 + 1, (total + h - 1) % 6 + 1]


assert [cast(d) for d in (19, 20)] == q["printed_date"]
assert [cast(20)] * 2 == q["zi_start"]
assert {k for n, _, k, _ in a["literal_labels"] if k.startswith("夜")} == {"夜子" + x + "刻" for x in "初一二三"}
assert all(("ZYF", n) in pages for n, *_ in a["literal_labels"])
assert "子正三刻" in {v[2] for v in a["literal_labels"]}
assert ("ZYF", 244) not in fresh
for d, (page, date, following, time) in zip(a["diary"], [(22, [1, 29, "庚午"], "辛未", 1423), (55, [2, 30, "庚子"], "辛丑", 1402)], strict=True):
    assert d["page"] == page and d["date"] == date
    assert following in pages["LCM", 25 if page == 22 else 57]["scope"]
    assert date[2] in d["reading"] and d["term"] in d["reading"]
    label = re.search(r"夜子初.*?分", d["reading"])[0]
    assert minute(label) == time and d["residue"] == time % 15
    short, = [s for n, day, s, t in a["literal_labels"] if n == 244 and day.endswith(date[2]) and t == d["term"]]
    p = 1380 + 15 * "初一二三".index(short[2])
    assert d["mark"] == list(divmod(p, 60))
    assert d["floor"] == (time // 15 * 15 == p)
    assert d["nearest"] == ((time + 7) // 15 * 15 == p)
    assert all((p + residue) // 15 * 15 == p for residue in range(15))
    assert p != time and p % 60 != 0
assert [(v["secure"], v["floor"], v["nearest"]) for v in a["diary"]] == [(True, True, False), (False, True, True)]
print("B1102 OK: three controls, midnight pair, two late-zi labels, one discriminatory minute")
