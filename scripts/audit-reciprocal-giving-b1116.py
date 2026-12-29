"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/RECIPROCAL-GIVING-FOOD-AND-NAME-VARIANTS-B1116.json"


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

assert len(pages) == 11
assert {(k,n) for (k,n),v in pages.items() if v["coverage"]=="new_page"} == {("D",27),("D",28),("E",41)}
prior = read(a["prior"][0])["related_recheck"]
assert "又如无生体之卦則名无成就" in prior["庆应32左5–7"]
assert "若無尅體之卦。則名易就" in prior["文明68列10–12"]
n = a["names"]
assert n["D"] == n["H2"] == ["若又無如克體", "名易就", "卦體"]
assert n["K"] == ["又如無生體", "名無成就", "用卦中"]
assert n["W"] == ["若無克體"] + n["D"][1:]
f = a["food"]
assert f["D"] == f["W"] == f["H2"] == ["食","身","酒肉醉飽"]
assert f["K"] == ["魚","體","酒醉食飽"]
assert a["parallels"]["food"] == [["用生體","必豐"], ["體生用","難就"], ["比和","豐足"]]
assert "偶中" in a["commentary"]["review"] and "鸡" in a["commentary"]["diagram"]
rows = {r[0]:r for r in read(a["prior"][1])["rows"]}
element = dict(zip(G, "金金火木木水土土"))
beats = dict(zip("金木土水火", "木土水火金"))
assert beats[element[rows["今日动静如何"][2][1]]] == element[rows["今日动静如何"][2][0]]
checks = a["name_controls"]["rows"]
for key, title in checks:
    r = rows[title][2]
    no_feed = not edges(r)[0]
    no_control = all(beats[element[g]] != element[r[0]] for g in r[1:])
    assert key == str(int(no_feed)) + str(int(no_control))
assert {k for k,_ in checks} == {"00","01","10","11"}
assert not a["lineage_decided"]
print("B1116 PASS | three name readings | two food readings | four independent conditions")
