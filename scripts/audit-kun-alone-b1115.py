"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/READING-KUN-ALONE-WITHOUT-THE-CASTING-LABELS-B1115.json"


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

G = "乾兌離震巽坎艮坤"
patterns = [7, 3, 5, 1, 6, 2, 4, 0]


def name(bits):
    return G[patterns.index(bits & 7)]


def roles(top, bottom, moving):
    raw = (patterns[top - 1] << 3) + patterns[bottom - 1]
    change = raw ^ (1 << (moving - 1))
    pair = name(raw >> 3) + name(raw)
    return ((pair if moving <= 3 else pair[::-1]) + name(raw >> 2) +
            name(raw >> 1) + name(change if moving <= 3 else change >> 3))


def edges(r):
    element = dict(zip(G, "金金火木木水土土"))
    gives = dict(zip("金水木火土", "水木火土金"))
    letters = "BUTLV"
    result = [[], [], []]
    for i, src in enumerate(r):
        for j, dst in enumerate(r):
            if gives[element[src]] == element[dst]:
                result[0 if j == 0 else 1 if i == 0 else 2].append(letters[i] + "→" + letters[j])
    return result

from collections import Counter
from itertools import product


def cast(values):
    x, y = sum(values[:3]), sum(values[3:])
    m = (x + y - 1) % 6 + 1
    return (x, y, m, roles((x - 1) % 8 + 1, (y - 1) % 8 + 1, m))


counts = Counter(cast(t) for t in product(range(1, 5), repeat=6))
assert sum(counts.values()) == 4096
mutual = lambda r: set(r[2:4]) == set("震兌")
assert {r[2:4] for x, y, m, r in counts if mutual(r)} == {"震兌"}
expected = {(x, y, m, r): k for x, y, m, r, k, _, _ in a["mutual_rows"]}
assert {q: k for q, k in counts.items() if mutual(q[3])} == expected
charts = {"艮巽":"蠱", "艮乾":"大畜", "坤巽":"升", "坤乾":"泰", "離乾":"大有", "坎乾":"需"}
for x, y, m, r, k, orig, change in a["mutual_rows"]:
    assert charts[r[:2] if m <= 3 else r[1::-1]] == orig
    assert charts[r[0]+r[-1] if m <= 3 else r[-1]+r[0]] == change


def scan(pool, rules):
    nums = [len(pool)]
    for f in rules:
        pool = [t for t in pool if f(cast(t)[3])]
        nums.append(len(pool))
    return nums, pool


all_t = list(product(range(1,5), repeat=6))
t64 = [t for t in all_t if t[0] == t[4] == t[5] == 1]
t4 = [t for t in t64 if t[1] == 4 and set(t[2:4]) <= {2,3}]
rules = [mutual, lambda r: "坤" in r, lambda r: "坎" not in r,
         lambda r: r.count("坤") == 1, lambda r: "艮" not in r]
s1, s2, s3 = [scan(pool, rules) for pool in (all_t, t64, t4)]
assert [s[0] for s in (s1, s2, s3)] == [x[1:] for x in a["sets"]]
assert {cast(t) for t in s1[1]} == {(8,5,1,"坤巽震兌乾")}
weak = [lambda r: "震" in r[2:4], lambda r: "兌" in r] + rules[1:]
assert scan(all_t, weak) == (a["weak"], s1[1])
old = read(a["prior"][0])["synthetic"]["same_output"]
assert {t[1:4] for t in s2[1]} == {(o["日"],o["動"],o["靜"]) for o in old}
old4 = read(a["prior"][1])["synthetic"]["rows"]
assert {cast(t)[:3] for t in t4} == {(o["upperRaw"],o["lowerRaw"],o["line"]) for o in old4}
assert all(not edges(cast(t)[3])[0] for t in t4)
assert list(s3[1][0]) == a["witness"]["weights"] == read(a["prior"][2])["input"]["today"]
for projection, entry in zip([lambda r:r, lambda r:r+r[0], lambda r:r[:-1],
                              lambda r:r[0]+r[2:]], a["sensitivity"]):
    subset = a["mutual_rows"][:]
    seq = []
    for j,f in enumerate(rules[1:]):
        subset = [row for row in subset if f(projection(row[3]))]
        if j > 0:
            seq.append(sum(row[4] for row in subset))
    assert seq == entry[1:4] and [x[5] for x in subset] == entry[4]
assert not a["predictive"]
print("B1115 PASS | 4096 assignments | 4 casts | two mutual readings | four scopes")
