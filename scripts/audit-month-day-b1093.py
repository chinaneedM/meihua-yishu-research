"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/PHILOLOGY-MONTH-DAY-AND-DIRECTION-B1093.json"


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
from itertools import product

assert fresh=={("D",25),("D",34),("D",37)}
assert len(pages)==15
assert a["parallel"]["W60"]["page"]==["艮兌","坎"]
assert a["parallel"]["W60"]["index"]==["坎兌","坎艮"]
assert a["parallel"]["D25"]["status"]=="unclear"
branches="子丑寅卯辰巳午未申酉戌亥"
def pair(z):
    return next(row[1:] for row in a["order"] if z in row[0])
assert sorted("".join(r[0] for r in a["order"]))==sorted(branches)
assert [pair(z)[0] for z in branches]==list("水土木木土火火土金金土水")
assert [pair(z)[1] for z in branches]==list("火水土土水金金水木木水火")
def label(z,t):
    return "旺" if pair(z)[0]==t else "衰" if pair(z)[1]==t else "缺"

trigrams="金金火木木水土土"
case_counts=Counter()
incidence=Counter()
for m,d in product(branches,repeat=2):
    overlap=[n for n,t in enumerate(trigrams,1) if {label(m,t),label(d,t)}=={"旺","衰"}]
    incidence[str(len(overlap))]+=1
    if overlap:
        case_counts["opposite"]+=1
    elif pair(m)==pair(d):
        case_counts["same"]+=1
    else:
        case_counts["different_no_opposite"]+=1
assert dict(incidence)==a["diagnostic"]["trigram_conflicts"]=={"0":88,"1":24,"2":32}
assert dict(case_counts)==a["diagnostic"]["branch_pairs"]=={"opposite":56,"same":32,"different_no_opposite":56}
assert [z for z in branches if label(z,"水")=="旺"]==list("子亥")
assert [z for z in branches if label(z,"水")=="衰"]==list("丑辰未戌")
for m,d,t,expected in a["diagnostic"]["controls"]:
    assert label(m,t)+label(d,t)==expected
assert all(pair(z)==["土","水"] for z in "辰戌丑未")
print("B1093 PASS | 15 witness bindings | five branch groups | 144 ordered pairs | independent trigram counts")
