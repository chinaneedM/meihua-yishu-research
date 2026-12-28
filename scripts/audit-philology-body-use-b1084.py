"""B1084: directed relation controls, not predictive validation."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
a=json.loads((root/"docs/PHILOLOGY-BODY-USE-DIRECTED-RELATIONS-B1084.json").read_text())
i={e["id"]:e for e in json.loads((root/"docs/philology/TERM-OCCURRENCE-INDEX-R1.json").read_text())["entries"]}
cycle=["木","火","土","金","水"]
labels=["比和","體生用","體克用","用克體","用生體"]
for x in a["fixture"]:
    assert labels[(cycle.index(x["use"])-cycle.index(x["body"]))%5]==x["relation"]
assert len(a["fixture"])==5 and len({x["relation"] for x in a["fixture"]})==5
for x in a["phases"]:
    assert x["text"]=="先"+x["use"]+"後"+x["change"]
assert len(a["phases"])==2
for c in a["corrections"]:
    assert i[c["supersedes"]]["revision_of"]==c["old"]
    assert i[c["id"]]["supersedes"]==c["supersedes"]
    assert i[c["id"]]["correction"]["replacement"] is None
assert i["MH-LEX-0004"]["term"]=="人品"
for e in a["entries"]:
    assert i[e["id"]]["audit"]=="docs/PHILOLOGY-BODY-USE-DIRECTED-RELATIONS-B1084.json" and i[e["id"]]["status"]==e["status"]
assert len(a["views"])==9 and all(v["witness"]=="W" and v["coverage"]=="re-read_existing" and v["zero_based"]==v["pdf_page"]-1 for v in a["views"])
assert a["ledger"]["new_page_coverage"]==a["ledger"]["new_predictive_validation"]==0
assert a["ledger"]["production_software_changed"] is False
print("B1084 PASS: 5 relation controls, 2 stage controls, append-only corrections")
