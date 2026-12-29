"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/KAN-NOURISHES-THE-BODY-AND-THE-PUNCTUATION-OF-YONG-B1112.json"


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

assert len(pages)==10 and not fresh
assert {("D",39),("D",40),("H2",55),("H2",56)} <= pages.keys()
assert {n for k,n in pages if k=="W"}=={60,61,66,90,96,97}
for v in a["views"]:
    assert re.fullmatch("[a-f0-9]{64}", v.get("render_sha256") or v["preview_sha256"])
coll={k:r for k,*r in a["collation"]}
assert len(coll)==7 and all(k in source for k in coll if k.startswith("MH-"))
assert all(coll[k][:4]==["之","用","中","六卦"] for k in ("D","W","H2","MH-S-0709"))
assert coll["MH-S-1694"]==coll["MH-S-2808"]==["也","巽","","","逗号"]
assert coll["W"][4]=="圈" and coll["MH-S-2809"][4]=="逗号在用卦后"
u=a["punctuation"]
assert not u["inside_last_clause"] and u["W96"][0]==["巽木為體","用卦坎水生之"]
assert u["W96"][1][1]=="坎生體用也" and len(u["W96"][2])==3
charts=read(a["prior"][1])["calculation"]["charts"]
G="乾兌離震巽坎艮坤"
def six(row):
    return [G[x-1] for group in ("p","i","c") for x in row[group]]


r=a["roles"]
assert charts[1]["m"]==5
assert six(charts[1])==r["slots"] and r["slots"].count("坎")==1
assert [r["use"],r["body"]]==r["slots"][:2]==["坎","巽"]
element=dict(zip(G,"金金火木木水土土"))
produces=dict(zip("木火土金水","火土金水木"))
assert [x for x in r["slots"][:2] if element[x]==produces[element["坎"]]]==r["actual_targets"]==["巽"]
assert r["rejected_joint_target"]==r["use"] and produces[element["坎"]]!=element[r["use"]]
assert "坎" not in six(charts[0])
assert [row[0] for row in r["reading_rank"]]==list("ABCD")
assert [z[1] for z in a["parallel"][-2:]]==["氣旺而又逢生","體衰而有生體之卦"]
assert [z[-1] for z in a["scope"]]==[[],[],["年","月","日"],["年"],["年","月"],["年"]]
assert a["scope"][-1][1]=="不見坎" and a["scope"][-1][2]=="仍利水年"
flags=a["inference"]
assert flags["source_can_be_named"] and flags["near_spring_days"] is None
assert not any(flags[k] for k in ("ellipsis_fixed","force_body_strength","force_water_strength","select_day_or_term_boundary"))
print("B1112 OK: ten pages, seven readings, one direction of production, no calendar decision")
