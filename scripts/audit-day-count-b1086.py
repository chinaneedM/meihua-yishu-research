"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-DAY-COUNT-AND-EVENT-SCOPE-B1086.json"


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

assert len(pages) == 18 and fresh == {("H2", n) for n in range(68, 75)}
reused = [v for v in a["views"] if v["coverage"] == "reuse_B1085"]
prior = read("docs/PHILOLOGY-BODY-USE-PARALLEL-READINGS-B1085.json")
assert {v["pdf_page"] for v in reused} == {58, 67}
for v in reused:
    assert any(all(u[t] == v[t] for t in ("witness", "pdf_page", "receipt"))
               for u in prior["views"])
rows = {r["layer"]: r for r in a["brush_variants"]}
assert len(rows) == 4 and rows["W-search"]["witness"] == rows["W-image"]["witness"] == "W"
assert rows["W-image"]["small"] == "即以日卦之可也"
assert rows["W-search"]["small"] == "則以日計之可也"
assert rows["T3"]["small"] == "以日卦之數可也"
assert rows["H2-image"]["small"] == "以日計之可也"
assert rows["W-image"]["hu"] == "有" and rows["T3"]["hu"] == "无"
assert all(x["specific_day_algorithm"] is None for x in rows.values())

# Model only the local words. No calendar, event forecast or corpus-wide rule.
def render_probe(duration, stance):
    unit = {"可久": "年", "不可久": "月", "至速": "日", None: None}[duration]
    pace = {"行": "速", "坐": "遲", "立": "半遲半速", None: None}[stance]
    return [unit, pace, None]


cases = a["scope_probes"]
assert len({(x["duration"], x["stance"]) for x in cases}) == len(cases)
for c in cases:
    assert render_probe(c["duration"], c["stance"]) == c["result"]
assert {(x["duration"], x["stance"]) for x in cases} == {
    ("可久", "行"), ("至速", "行"), (None, "行"), ("至速", "坐"),
    ("不可久", "立"), ("至速", None)}
assert a["scope_limit"]["tier_threshold"] is None
print("B1086 PASS: 4 readings, 7 new page references, 6 scope controls")
