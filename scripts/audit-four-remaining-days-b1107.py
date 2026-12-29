"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/FOUR-DAYS-LEFT-AND-SPRING-OF-NEXT-YEAR-B1107.json"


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
h, months, strength, contrasts, annual, full = map(read,a["prior"])
for key in ("LC2","LC3"):
    for (k,n),v in pages.items():
        if k==key:
            assert re.fullmatch("[a-f0-9]{64}",v["render_sha256"]) and 1<=n<=a["witnesses"][k]["pdf_pages"]
assert a["witnesses"]["LC2"]["sha256"] == full["witnesses"]["LC2"]["sha256"]
verse, ny = a["verse"], a["new_year"]
assert verse["tentative"].replace("厤","曆") == verse["normal"] == "殘曆猶餘四，明年已立春"
assert {("LC2",n) for n in [162,163,189,190,191]} <= pages.keys()
assert "庚寅" in pages["LC3",5]["scope"] and "庚寅除夕" in pages["LC3",12]["scope"]
assert "".join(k[0] for k in ny["parse"]) in ny["heading"]
assert "".join(k[1] for k in ny["parse"]) == "辛卯"
assert ny["heading"].endswith("正月元日丙寅")
t0 = date.fromisoformat(verse["date"])
assert str(t0) == full["rollover"]["date"]
D = a["dates"]
assert all((key,p) in pages for n,day,key,p in D)
assert D[1][:2]==D[2][:2] == [27,"壬戌"]
unique = D[:2]+D[3:]
assert [v[0] for v in unique] == [26,27,28,29,30,1]
T,B = "甲乙丙丁戊己庚辛壬癸","子丑寅卯辰巳午未申酉戌亥"
def gz(i):
    return T[i%10]+B[i%12]


assert [v[1] for v in unique] == [gz(j) for j in range(57,63)]
assert [v[0] for v in unique[1:-1]] == ny["remaining"] and len(ny["remaining"]) == 4
assert str(t0+timedelta(days=len(unique)-1)) == ny["date"]
c = a["historical_control"]
assert [c["minor_cold"],c["spring"]] == [annual["rows"][i][9][:10] for i in [22,24]]
assert c["date"] in a["witnesses"]["SB0110"]["url"]
assert ["十二",30,c["day"]] == annual["months"][-1][:3]
assert [149,"十二",c["day"]] in full["month_starts"]
t = date.fromisoformat(c["date"])
assert [(t-date.fromisoformat(c["minor_cold"])).days,(t0-t).days] == c["offsets"] == [5,25]
assert t+timedelta(days=30) == date.fromisoformat(ny["date"])
assert c["day"]==gz(57-25)=="丙申"
assert c["inputs"]==[3,12,1,7]
y,m,n,H = c["inputs"]
def apply(k):
    u = y+m+n+k
    return [(u-1)%8+1, (u+H-1)%8+1, (u+H-1)%6+1]


assert c["surname"]==[4,6,21]
assert [apply(k) for k in c["surname"]] == c["outputs"] == contrasts["models"]["12"]
assert c["day_strength"][0] == c["day"][1]
for key in ["month_strength","day_strength"]:
    b,s,w = c[key]
    assert [[hi,lo] for bs,hi,lo in strength["order"] if b in bs] == [[s,w]]
print("B1107 OK: four remaining days, five date steps, historical match with no discriminating power")
