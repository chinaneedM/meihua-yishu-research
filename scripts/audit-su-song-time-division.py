"""Research-only modular model of the 600-tooth timing design in Xin Yixiang Fayao.
The uniform 24 h normalization is a mathematical convention, not observed accuracy.
"""
from math import gcd, lcm
from fractions import Fraction
import json

N=600
K=6
H=50
MID=25

def cyclic(step,offset):
    return {(offset+i*step)%N for i in range(N//step)}

def audit():
    assert N//K==100 and N//H==12 and N//MID==24
    assert lcm(K,H)==150 and lcm(K,MID)==150
    phases=[]
    starts=cyclic(H,0)
    centers=cyclic(H,MID)
    for phase in range(K):
        ticks=cyclic(K,phase)
        overlap_start=starts&ticks
        overlap_center=centers&ticks
        report=ticks-starts
        count_by_hour=[sum(h*H < x < (h+1)*H for x in ticks) for h in range(12)]
        row=dict(phase=phase,overlap_start=sorted(overlap_start),overlap_center=sorted(overlap_center),
                 reports_excluding_initial=len(report),distinct_times=len(starts|centers|ticks),
                 strict_interior_tick_counts=count_by_hour)
        assert len(report)==(96 if phase%2==0 else 100)
        assert row['distinct_times']==120
        if phase%2==0:
            assert len(overlap_start)==4 and not overlap_center
            assert count_by_hour==[8]*12
        else:
            assert not overlap_start and len(overlap_center)==4
        phases.append(row)
    compatible=[r['phase'] for r in phases if r['reports_excluding_initial']==96]
    # No claim that the historical cycle starts at a given named branch or modern clock time.
    assert compatible==[0,2,4]
    # Rebase a compatible phase to a common tick/start by translation.
    for r in phases:
        if r['phase'] in compatible:
            p=r['overlap_start'][0]
            assert {(x-p)%N for x in cyclic(K,r['phase'])}==cyclic(K,0)
            assert {(x-p)%N for x in starts}==starts
    normalized_seconds={'tooth':Fraction(86400,N),'ke':Fraction(86400,100),'shi':Fraction(86400,12),'half_shi':Fraction(86400,24)}
    assert list(normalized_seconds.values())==[144,864,7200,3600]
    return {'result':'PASS','cycle_teeth':N,'tick_stride':K,'hour_stride':H,'initial_count':12,'center_count':12,
            'overlap_period_teeth':150,'compatible_phases_mod_6':compatible,'phases':phases,
            'normalized_seconds':{k:int(v) for k,v in normalized_seconds.items()},
            'scope':'formal reconstruction, no historical phase label, clock accuracy, or casting-rule conclusion'}

if __name__=='__main__':
    print(json.dumps(audit(),ensure_ascii=False,separators=(',',':')))
