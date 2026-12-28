"""B1081: preserve philological evidence levels and check bounded input counterfactuals."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
A=read("docs/PHILOLOGY-AND-CASTING-ANCHORS-B1081.json")
I=read("docs/philology/TERM-OCCURRENCE-INDEX-R1.json")
REG=read("docs/SOURCE-REGISTRY-R1.json")["sources"]
R={r["id"]:r for r in REG}
def rem(x,n): return (x-1)%n+1
def calc(mode, p):
    if mode=="date":
        return [rem(sum(p[:-1]),8),rem(sum(p),8),rem(sum(p),6)]
    return [rem(p[0],8),rem(p[1],8),rem(sum(p),6)]
def main():
    pages={f'{v["witness"]}{v["pdf_page"]}' for v in A["views"]}
    assert len(pages)==17==len(A["views"])
    assert sum(v["witness"]=="W" for v in A["views"])==8
    assert sum(v["witness"]=="H" for v in A["views"])==9
    assert all(v["coverage"]=="re-read_existing" and v["zero_based"]==v["pdf_page"]-1 for v in A["views"])
    entries=A["entries"]
    assert len(entries)==12==len({e["id"] for e in entries})
    indexed={e["id"]:e for e in I["entries"]}
    for e in entries:
        assert set(e["anchors"])<=pages
        assert e["preferred"] and e["alternatives"] and e["limit"] and e["impact"]
        assert e["status"] in {"preferred_in_context","witness_variant","open_scope","open_variant"}
        assert indexed[e["id"]]["audit"]=="docs/PHILOLOGY-AND-CASTING-ANCHORS-B1081.json" and indexed[e["id"]]["entry_id"]==e["id"]
        assert all(x in R for x in e["support"])
    assert len(A["source_groups"]["book_catalog_only"])==4
    assert len(A["source_groups"]["dictionary_and_parallel_read"])==8
    for e in A["sources"]:
        assert R[e["id"]]["url"]==e["url"] and R[e["id"]]["access_level"]==e["access_level"]
        assert not R[e["id"]]["image_verified"]
    assert len(A["cases"])==6
    for c in A["cases"]:
        assert set(c["witness_pages"])<=pages
        assert c["physical_anchor"] in {"NO_INDEPENDENT_TIMESTAMP","NOT_A_CLOCK_INPUT"}
    assert sum(c["physical_anchor"]=="NOT_A_CLOCK_INPUT" for c in A["cases"])==1
    for c in A["counterfactuals"]:
        assert calc(c["mode"],c["parts"])==c["result"]
    assert len(A["counterfactuals"])==5
    assert [c["result"] for c in A["counterfactuals"]]==[[1,5,5],[1,6,6],[2,6,6],[8,5,1],[8,5,2]]
    assert A["ledger"]["new_page_coverage"]==A["ledger"]["new_predictive_validation"]==A["ledger"]["new_rules"]==0
    assert not A["ledger"]["production_software_changed"]
    assert "PHILOLOGY-RESEARCH-PROTOCOL-R1.md" in (ROOT/"docs/PROJECT-WORK-PACKAGE-EXECUTION-R1.md").read_text()
    print("B1081 PASS: 17 existing page mappings, 12 term records, 6 role records, 5 counterfactuals; 4 catalogue-only books")
if __name__=="__main__":
    main()
