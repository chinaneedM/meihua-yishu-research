"""B1083 limited positive-integer arithmetic and provenance guards; no production rule."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
a = json.loads((root / "docs/PHILOLOGY-ARITHMETIC-SCOPE-B1083.json").read_text())
idx = json.loads((root / "docs/philology/TERM-OCCURRENCE-INDEX-R1.json").read_text())
reg = json.loads((root / "docs/SOURCE-REGISTRY-R1.json").read_text())
def r(n, d):
    if not isinstance(n, int) or n <= 0:
        raise ValueError("positive integer scope")
    return n % d or d
checks = 0
for x in a["historical"]:
    assert r(sum(x["raw"]),6) == x["raw_line"] == x["attested_line"]
    assert r(sum(x["reduced"]),6) == x["reduced_line"]
    assert (x["raw_line"] != x["reduced_line"]) == x["discriminating"]
    checks += 1
assert sum(x["discriminating"] for x in a["historical"]) == 2
d=a["synth"]["dimension"]
assert r(sum(d["parts"]),6)==d["no_hour_line"]==5
assert r(sum(d["parts"])+d["hour"],6)==d["with_hour_line"]==3
checks+=1
for x in a["synth"]["exact_division"]:
    assert x["n"] % x["d"] == x["ordinary_remainder"] == 0
    assert r(x["n"],x["d"])==x["candidate"]
    checks+=1
assert checks==6
for n in (0,-1,None):
    try: r(n,6)
    except ValueError: pass
    else: raise AssertionError("invalid raw input accepted")
assert len(a["views"])==20 and len({(v["witness"],v["pdf_page"]) for v in a["views"]})==20
assert all(v["zero_based"]==v["pdf_page"]-1 and v["coverage"]=="re-read_existing" for v in a["views"])
i={x["id"]:x for x in idx["entries"]}
assert len(a["entries"])==7 and len(i)==len(idx["entries"])
for e in a["entries"]:
    assert i[e["id"]]["audit"]=="docs/PHILOLOGY-ARITHMETIC-SCOPE-B1083.json"
    assert i[e["id"]]["term"]==e["term"] and i[e["id"]]["status"]==e["status"]
rs={x["id"]:x for x in reg["sources"]}
for sid in a["learning"]["catalogue_only"]:
    assert rs[sid]["access_level"]=="catalog_only"
assert a["ledger"]["new_page_coverage"]==a["ledger"]["new_predictive_validation"]==0
assert a["ledger"]["production_software_changed"] is False
print("B1083 PASS: 6 arithmetic groups; 7 lexical entries; 20 existing-page readbacks; provenance guards")
