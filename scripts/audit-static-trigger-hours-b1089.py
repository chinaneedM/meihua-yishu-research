"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-STATIC-OBJECTS-AND-TRIGGER-HOURS-B1089.json"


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

from itertools import product
from collections import Counter, defaultdict


def pos(n,m):
    return (n-1)%m+1


def calendar(s,h):
    return pos(s,8), pos(s+h,8), pos(s+h,6)


def directional(u,v,h):
    return u,v,pos(u+v+h,6)


assert fresh == {("D",13)}
assert len(pages)==17
assert a["lexical_alignment"] == {"D":["置","置成"],"H1":["置","置成"],"W":["植","置成"],"K":["植","初置時成器之時"]}
hours = range(1,13)
d, f = defaultdict(set), defaultdict(set)
for s,h in product(range(1,25),hours):
    d[calendar(s,h)].add(h)
for u,v,h in product(range(1,9),range(1,9),hours):
    f[directional(u,v,h)].add(h)
assert len(f)==384 and len(d)==192
counts = Counter()
for (u,v,m),fh in f.items():
    dh=d.get((u,v,m),set())
    assert dh=={h for h in hours if (h+u-v)%8==0 and (m-v)%2==0}
    assert fh=={h for h in hours if (h+u+v-m)%6==0}
    assert len(dh & fh)<=1
    if dh & fh:
        assert v%2==0
    counts["both_same_hour" if dh & fh else "both_disjoint" if dh else "directional_only"]+=1
assert counts == a["comparison"]["counts"] == {"both_same_hour":48,"both_disjoint":144,"directional_only":192}
for c in a["cases"]:
    raw = c["inputs"]
    p=tuple(c["chart"])
    if c["method"]=="date":
        assert calendar(sum(raw[:3]),raw[3])==p
        assert [h for h in hours if calendar(sum(raw[:3]),h)==p] == [raw[3]]
    else:
        assert directional(*raw)==p
    assert sorted(d[p])==c["calendar_hours"]
    assert sorted(f[p])==c["directional_hours"]
    assert not d[p] & f[p]
    assert sum(raw)==c["line_sum"]
assert calendar(27,7)==directional(3,2,5)==(3,2,4)
assert calendar(11,7)==directional(3,2,7)==(3,2,6)
print("B1089 PASS | 17 page bindings | date and directional comparison across 384 charts | examples")
