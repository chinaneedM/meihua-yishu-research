"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/ONE-FIRE-TWO-POSITIONS-AND-SPRING-PROXIMITY-B1108.json"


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

old,first,extra = [read(a["prior"][i]) for i in (3,4,8)]
G = "乾兌離震巽坎艮坤"
bits = ["111","110","101","100","011","010","001","000"]
assert {("D",7),("W",15),("K",7),("H1",33),("H1",34)} <= pages.keys()
for name,add,side,ti,yong,u,l,dui,li,phrase in a["roles"]:
    total=3+12+1+add
    top,bottom,moving=(total-1)%8,(total+7-1)%8,(total+7-1)%6
    lines = bits[bottom]+bits[top]
    mutual = [bits.index(lines[s:s+3]) for s in [2,1]]
    assert first["calculation"]["charts"][int(name=="田")]["i"] == [m+1 for m in mutual]
    assert side == int(moving>=3)
    assert [G[i] for i in ([top,bottom][side],[top,bottom][1-side],*mutual)] == [ti,yong,u,l]
    assert dui == mutual.index(1) == side and ti in "震巽"
    assert li == ("上互" if u=="離" else "下用") and "離" in [u,yong]
assert {row[0] for row in a["roles"]} == {"王","田"}
assert [row for row in a["direct"] if row[2]=="制"] == [["田","互离","制","互兑"],["王","用离","制","互兑"]]
assert [row for row in a["direct"] if row[2]=="泄"] == [["王","用离","泄","体震"]]
v=a["variant"]
assert "〔不〕" in v["H2"] and all("用火" in v[k] for k in ("D","W"))
assert re.fullmatch("[a-f0-9]{64}",v["H2_crop_sha256"])
assert "否定" in v["readings"][1][2] and "仅" in v["direct_scope"]
sample = []
for row in old["tables"]["rows"]:
    d,snow,cold,spring,ny = map(date.fromisoformat,row["dates"])
    assert snow < d < spring and d!=cold
    sample.append([str(d),(d-cold).days,(spring-d).days,(ny-d).days])
assert sample == a["sample"] and len(sample)==17
c = a["diagnostic"]
before = [dist for _,delta,dist,_ in sample if delta<0]
after = [dist for _,delta,dist,_ in sample if delta>0]
assert len(before)==c["pre_minor_cold"]==8 and len(after)==c["post_minor_cold"]==9
assert [max(after),min(before)]==c["gap"]==[28,31]
def exact_cutoffs(points):
    return [x for x in range(61) if all((dist<=x)==(delta>0) for _,delta,dist,_ in points)]


assert exact_cutoffs(sample)==c["cutoffs"]==[28,29,30]
supplement = extra["historical_control"]
assert exact_cutoffs(sample+[[supplement["date"],*supplement["offsets"],30]]) == c["cutoffs"]
print("B1108 OK: two role reversals, one disputed negative, 17 dates, 3 observationally identical cutoffs")
