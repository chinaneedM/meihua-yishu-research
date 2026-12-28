"""B1079 interval inverses and minimum positive-label discrimination, not prediction."""
from itertools import product, combinations
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
A=json.loads((ROOT/"docs/HISTORICAL-TIME-INTERVAL-IDENTIFIABILITY-B1079.json").read_text(encoding="utf-8"))
O=A["model"]["offsets_s"]
P={d+b:[(max(-O[d],86400*n-3600-O[b]),min(86400-O[d],86400*n+3600-O[b])) for n in (0,1)] for d,b in product(O,repeat=2)}
def possible(k,t,u):
    return any(s-u<=t<e+u for s,e in P[k])
def stable(k,t,u):
    return any(s+u<=t<e-u for s,e in P[k])
def minimum(k,u):
    rivals=set(P)-{k}
    ends=sorted({v+du for rs in P.values() for s,e in rs for v in (s,e) for du in (-u,u)})
    masks={frozenset(j for j in rivals if not possible(j,t,u)) for t in ends if stable(k,t,u)}
    masks.discard(frozenset())
    # Exact search using combinations independent of JS DP.
    for n in range(1,len(rivals)+1):
        if any(set().union(*q)==rivals for q in combinations(masks,n)):
            return n
    return None
def main():
    assert O=={"C":0,"M":-1200,"A":-1593}
    assert {k:[list(v) for v in rs] for k,rs in P.items()}==A["model"]["policies"]
    assert all(sum(e-s for s,e in rs)==7200 and len(rs)==2 and rs[0][1]<rs[1][0] for rs in P.values())
    common=[[max(rs[i][0] for rs in P.values()),min(rs[i][1] for rs in P.values())] for i in (0,1)]
    assert common==A["model"]["common_intersection"]==[[1593,3600],[84393,86400]]
    assert sum(e-s for s,e in common)==A["model"]["total_common_s"]==4014
    for obs in A["model"]["observations"]:
        t,u=obs["center_s"],obs["radius_s"]
        assert [k for k in P if possible(k,t,u)]==obs["possible"]
        assert [k for k in P if stable(k,t,u)]==obs["stable"]
    for row in A["model"]["positive_only_designs"]:
        u=row["radius_s"]
        for k, recorded in row["policies"].items():
            m=minimum(k,u)
            assert m==(recorded["minimum"] if recorded else None),(k,u)
            if recorded:
                ts=recorded["centers_s"]
                assert len(ts)==m
                assert all(stable(k,t,u) for t in ts)
                assert all(any(not possible(j,t,u) for t in ts) for j in P if j!=k)
    rows={r["radius_s"]:r["policies"] for r in A["model"]["positive_only_designs"]}
    assert rows[120]["MM"]["minimum"]==4
    assert all(rows[196].values()) and [k for k,v in rows[197].items() if v]==["CC"]
    assert not any(rows[600].values())
    shared=A["shared_bias"]
    e1=[e for e in range(-30,31) if 3590+e>=3600]
    e2=[e for e in range(-30,31) if 3610+e<3600]
    assert [min(e1),max(e1)]==shared["records"][0]["allowed_e"]
    assert [min(e2),max(e2)]==shared["records"][1]["allowed_e"]
    assert not set(e1)&set(e2) and shared["common_e"] is None
    phase=A["phase"]["seasonal_stress"]
    for row in phase["rows"]:
        u=row["radius_s"]
        for k, offsets in phase["offsets_s"].items():
            ranges=[[edge-30-u+off+1,edge+30+u+off] for edge,off in zip(phase["edge_centers_s"],offsets)]
            a,b=max(r[0] for r in ranges),min(r[1] for r in ranges)
            assert ranges==row["policies"][k]["integer_closed_phase_ranges"]
            assert ([a,b] if a<=b else None)==row["policies"][k]["intersection"]
    assert all(phase["rows"][2]["policies"][k]["intersection"] is None for k in ("C","M"))
    assert all(phase["rows"][3]["policies"][k]["intersection"] is not None for k in ("C","M"))
    assert len(A["record_fields"])==8
    assert A["ledger"]["new_predictive_validation"]==A["ledger"]["new_page_coverage"]==0
    assert not A["ledger"]["production_software_changed"]
    print("B1079 PASS: 9 inverse policies, 54 minimum-cover comparisons, 8 timestamp probes, shared-bias and phase controls")
if __name__=="__main__":
    main()
