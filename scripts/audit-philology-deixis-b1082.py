"""B1082 bounded semantic counterexamples and append-only term index."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
A=read("docs/PHILOLOGY-DEIXIS-AND-CLAUSE-SELECTION-B1082.json"); I=read("docs/philology/TERM-OCCURRENCE-INDEX-R1.json"); OLD=read("docs/PHILOLOGY-AND-CASTING-ANCHORS-B1081.json")
R={x["id"]:x for x in read("docs/SOURCE-REGISTRY-R1.json")["sources"]}
def rem(x,n):return (x-1)%n+1
def cast(u,l,h):return [rem(u,8),rem(l,8),rem(u+l+h,6)]
def main():
    new={x["witness"]+str(x["pdf_page"]) for x in A["views"]}
    inherited={x["witness"]+str(x["pdf_page"]) for x in A["reused_views"]}
    assert len(new)==9 and len(inherited)==10 and not new&inherited
    assert all(x["coverage"]=="re-read_existing" for x in A["views"])
    assert all(x["coverage"]=="same_turn_B1081_reuse" for x in A["reused_views"])
    old={x["id"]:x for x in OLD["entries"]}; ix={x["id"]:x for x in I["entries"]}
    assert [x["id"] for x in I["entries"][:12]]==[x["id"] for x in OLD["entries"]]
    assert len(A["entries"])==7
    for e in A["entries"]:
        assert e["revision_of"] in old and set(e["anchors"])<=new|inherited
        assert e["alternatives"] and e["limit"] and ix[e["id"]]["audit"]=="docs/PHILOLOGY-DEIXIS-AND-CLAUSE-SELECTION-B1082.json"
        assert all(k in R for k in e["support"])
    for r in A["labels"]:
        assert set(r["views"])<=new|inherited
        assert r["moving"]==cast(r["upper"],r["lower"],r["hour"])[2]
        assert r["observer_coordinates"]=="not_recorded"
    a,b=A["vector_fixture"]["rows"]
    assert a["from"]==b["to"] and a["to"]==b["from"]
    assert a["heading"]!=b["heading"] and a["literal_trigram"]==b["literal_trigram"]=="巽"
    assert a["chart"]==b["chart"]==cast(1,5,4)
    assert a["wrong_uniform_heading"]==b["wrong_uniform_source"]==cast(1,1,4)
    ss=A["speech_fixture"]; assert ss["counts"]==[2,4,6]
    for r in ss["rows"]:assert cast(*r["parts"],0)==r["result"]
    assert len({tuple(r["result"]) for r in ss["rows"][:5]})==5
    assert ss["rows"][3]["result"]==ss["rows"][5]["result"]
    for s in A["sources"]:assert R[s["id"]]["url"]==s["url"] and not R[s["id"]]["image_verified"]
    assert len(A["learning"]["catalogue_only"])==4 and all(R[k]["access_level"]=="catalog_only" for k in A["learning"]["catalogue_only"])
    assert A["ledger"]["new_page_coverage"]==A["ledger"]["new_predictive_validation"]==A["ledger"]["new_rules"]==0
    assert not A["ledger"]["production_software_changed"]
    print("B1082 PASS: 7 index additions, 9 re-read pages, 10 reused pages, 5 historical formula readbacks, 2 path and 6 clause counterfactuals")
if __name__=="__main__":main()
