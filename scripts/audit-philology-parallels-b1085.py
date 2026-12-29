"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-BODY-USE-PARALLEL-READINGS-B1085.json"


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

assert len(pages) == 40 and fresh == {("H2", n) for n in range(58, 68)}
assert pages["H2", 64]["preview_width"] == 250
assert a["witnesses"]["H1"]["source"] != a["witnesses"]["H2"]["source"]
assert a["variants"]["selection"] == {"W109": "俱取", "H2:65": "但取", "T3": "但取"}
assert a["variants"]["cow_negative"] == {"W58": "不生", "H2:7": "不生", "K22": "不克"}

# Bottom to top. The change column refers only to the changed moving trigram.
names = {"111": "乾", "110": "兌", "101": "離", "100": "震",
         "011": "巽", "010": "坎", "001": "艮", "000": "坤"}
elem = dict(zip("乾兌離震巽坎艮坤", "金金火木木水土土"))
cycle = "木火土金水"


def relation(actor, target):
    return ("比", "生", "克", "被克", "受生")[(cycle.index(elem[target]) - cycle.index(elem[actor])) % 5]


def probe(row):
    bits = row["bottom_up"]
    m = row["moving"] - 1
    assert 0 <= m < 6
    use_side = int(m >= 3)
    use, body = (names[bits[i:i+3]] for i in (use_side*3, (1-use_side)*3))
    changed = bits[:m] + str(1-int(bits[m])) + bits[m+1:]
    after = names[changed[3*use_side:3*use_side+3]]
    lower, upper = names[bits[1:4]], names[bits[2:5]]
    pair = [lower, upper]
    um, bm = pair[use_side], pair[1-use_side]
    assert [body, use, lower, upper, bm, um, after] == row["slots"]
    want = row["predicate"]
    assert relation(after, body) == want
    selects = {"上互": [upper], "下互": [lower], "體互": [bm], "用互": [um],
               "皆取": pair, "只取震": [x for x in pair if x == "震"]}
    hits = {k: bool(xs) and all(relation(x, body) == want for x in xs)
            for k, xs in selects.items()}
    hits["任一"] = any(relation(x, body) == want for x in pair)
    assert hits == row["match"]
    return relation(use, body)


youth, cow = a["contrasts"]["narrative"]
assert [probe(youth), probe(cow)] == ["受生", "被克"]
for r in a["contrasts"]["negatives"]:
    role = relation(r["use"], r["body"])
    assert [role != "生", role != "克"] == r["not_generate_not_control"]
assert len({tuple(r["not_generate_not_control"]) for r in a["contrasts"]["negatives"]}) == 3
print("B1085 PASS: 40 page bindings, 10 new, 2 narratives, negation scope checked")
