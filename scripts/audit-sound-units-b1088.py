"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-SOUND-UNITS-AND-SPEECH-BOUNDARIES-B1088.json"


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

from collections import Counter

def pos(x, m):
    return (x - 1) % m + 1


def cast(x, y, s):
    return [pos(x, 8), pos(y, 8), pos(s, 6)]


def routes(a, b, h):
    t = a + b
    return [cast(a, b, t+h), cast(t, h, t+h), cast(t, t+h, t+h)]


assert fresh == {("D", 11), ("D", 12), ("D", 14)}
assert [x["id"] for x in a["entries"]] == ["MH-LEX-00"+str(i) for i in (47, 48, 49)]
f = a["formal"]
assert routes(1, 5, 10) == f["knock"] == [[1,5,4],[6,2,4],[6,8,4]]
assert routes(8, 8, 8) == [[8,8,6]]*3
assert routes(1,8,7) == [[1,8,4],[1,7,4],[1,8,4]]
count = Counter()
for x in range(1, 9):
    for y in range(1, 9):
        for h in range(1, 9):
            p, d, s = routes(x, y, h)
            assert p[2] == d[2] == s[2]
            assert (p == d) == (y%8 == h%8 == 0)
            assert (p == s) == (y%8 == (x+h)%8 == 0)
            assert (d == s) == ((x+y)%8 == 0)
            count[str(len(set(map(tuple, [p,d,s]))))] += 1
assert count == f["distinct"] == {"1":1,"2":77,"3":434}
for n in range(2, 98):
    group = {}
    for x in range(1,n):
        k = tuple(routes(x, n-x, 10)[0])
        group.setdefault(k, []).append(x)
    assert len(group) == min(n-1,8)
    for (u,l,m), starts in group.items():
        assert len(starts) == 1+(n-1-u)//8
        assert starts == list(range(u,n,8))
        assert l == pos(n-u,8) and m == pos(n+10,6)
    assert (max(map(len, group.values()))>1) == (n>=10)
assert routes(1,9,10)[0] == routes(9,1,10)[0] == f["first_alias"] == [1,1,2]
assert f["today"] == [1,4,3,3,1,1]
u, l = sum(f["today"][:3]), sum(f["today"][3:])
assert cast(u,l,u+l) == [8,5,1]
assert cast(7,8,15) == [7,8,3]
assert [cast(7,10,t) for t in (17,9)] == [[7,2,5],[7,2,3]]
print("B1088 PASS | witness readings | 512 residue triples | positive splits for totals 2..97 | case operands")
