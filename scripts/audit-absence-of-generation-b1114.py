"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/ABSENCE-OF-GENERATION-AND-ITS-DIRECTION-B1114.json"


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

assert len(pages) == 15
r = a["readings"]
assert r["D"] == r["H1"] and r["W"][2:5] == ["酒不醉", "義", "酒不多"]
assert r["D"][2:5] == ["酒不醉", "氣", "酒不醉"]
assert r["W"][:2] == ["震卦", "震兌"] and r["D"][:2] == ["震兌"] * 2
origin = read(a["prior"][0])["formal"]["caseRows"]
rows = a["rows"]
assert len(rows) == len(origin) == 15
for old, (title, nums, rs, *relations) in zip(origin, rows):
    assert title == old["title"]
    assert rs == roles(*nums) and relations == edges(rs)
    simplified = str.maketrans("兌離", "兑离")
    assert G[nums[0]-1].translate(simplified) == old["upper"]
    assert G[nums[1]-1].translate(simplified) == old["lower"]
    assert nums[2] == old["moving"]
    assert rs.translate(simplified) == old["body"] + "".join(o["trigram"] for o in old["roles"])


def pos(x, m):
    return (x - 1) % m + 1


p, t = a["input"]["peony"], a["input"]["today"]
assert [pos(sum(p[:3]), 8), pos(sum(p), 8), pos(sum(p), 6)] == rows[1][1]
assert [pos(sum(t[:3]), 8), pos(sum(t[3:]), 8), pos(sum(t), 6)] == rows[3][1]
assert rows[1][3:] == [[], ["B→V"], []]
assert rows[3][3:] == [[], ["B→L", "B→V"], []]
assert rows[8][3:] == [[], [], ["U→L", "U→V"]]
assert rows[0][3] == ["V→B"] and rows[5][3:] == [["U→B", "T→B"], [], []]
assert all(not rows[k][3] and not origin[k]["narrow"] for k in [1, 3, 6, 8])
assert not a["unique_reading"] and len(a["distinctions"]) == 4
print("B1114 PASS | 3 witnesses | 15 charts | incoming, outgoing and remaining pairs")
