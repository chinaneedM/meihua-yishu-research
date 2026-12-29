"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-LENGTH-HOUR-AND-DEJUTANG-B1087.json"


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

assert len(pages) == 22 and fresh == {("D", n) for n in (2, 8, 9, 10, 40, 41, 43, 44, 45)}
assert a["witnesses"]["D"]["source"] != "MH-S-0702"
assert a["ledger"]["new_independent_textual_lineages"] == 0
assert a["explicit_hour"] == {"D": [None, True], "H1": [None, True],
                              "K": [None, None], "W": [None, True]}
assert a["day_count"]["D45"] == a["day_count"]["H2_72"] != a["day_count"]["W114"]
# Positive counts only. 0 modulo a period selects the last position.
def residues(x, period):
    return (x - 1) % period + 1


def casts(x, y, h):
    full = x + y
    short = residues(x, 8) + residues(y, 8)
    return [residues(n, 6) for n in (full, full+h, short, short+h)]


d = a["identification"]
for c in d["examples"]:
    assert casts(*c["input"]) == c["lines"]
    assert len(set(c["lines"])) == c["distinct"]
seen = set()
for x in range(1, 25):
    for y in range(1, 25):
        for h in range(1, 13):
            q = ((x-1)//8 + (y-1)//8) % 3
            seen.add((q, h % 6))
            out = casts(x, y, h)
            assert len(set(out)) == d["class_table"][q][h % 6]
            assert (len(set(out)) == 4) == (q != 0 and h % 2 == 1)
            assert out == casts(x + 24, y, h) == casts(x, y + 24, h)
            assert out == casts(x, y, h + 6)
assert len(seen) == 18
assert sum(v == 4 for row in d["class_table"] for v in row) == 6
assert set(casts(9, 4, 1)) == {1, 2, 5, 6}
print("B1087 PASS: 22 bindings, 9 D pages, 18 residue classes and 6912 positive inputs")
