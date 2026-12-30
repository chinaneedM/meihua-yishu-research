"""B1183: distinguish recorded visible eclipse, geometric contact and time labels."""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def check(a):
    d = a['data']
    m = d['model']
    times = m['minutes']
    bounds = [(735, 750), (765, 780), (810, 825)]
    def matches(ts):
        return [lo <= x < hi for x, (lo, hi) in zip(ts, bounds)]
    def branches(ts):
        return ['午' if 660 <= t < 780 else '未' if 780 <= t < 900 else 'other' for t in ts]
    checks = {
        'sexagenary_date': (math.floor(m['jd0']+0.5)+49)%60 == 37,
        'order': all(v[0] < v[1] < v[2] for v in times.values()),
        'apparent_minus_mean': all(abs(a-b-e)<0.002 for a,b,e in zip(times['LAT'],times['LMT'],m['equation_minutes'])),
        'fixed_zone_conversion': all(abs(a-b-14.4)<0.002 for a,b in zip(times['UTC_plus_8'],times['LMT'])),
        'conditional_ordinal_match': matches(times['LAT'])==[True,True,True] and matches(times['LMT'])==[False,False,False],
        'no_robust_C4_discrimination': m['sensitivity_LAT_C4'][0] < 810 < m['sensitivity_LAT_C4'][1] and abs(times['UTC_plus_8'][2]-810)<2,
        'same_branches': all(branches(v)==['午','午','未'] for v in times.values()),
        'height_discrepancy': 0.75 < m['true_alt_deg']-d['reported_alt_deg'] < 0.85,
        'height_inversion_not_maximum': 12 < m['height_inversion_minutes_after_max'] < 14,
        'scope': d['direct_divination_case'] is False and d['historical_clock_offset_minutes'] is None and d['source_image_verified'] is False,
    }
    assert all(checks.values()), checks
    return checks

def recompute(a):
    import swisseph as swe
    d=a['data']; m=d['model']; geo=tuple(m['geo_lon_lat_m'])
    jd=swe.julday(1631,10,25,0,swe.GREG_CAL)
    flags,t,attr=swe.sol_eclipse_when_loc(jd,geo,swe.FLG_MOSEPH)
    assert flags & swe.ECL_PARTIAL
    got={k:[] for k in ('LAT','LMT','UTC_plus_8')}
    for x in (t[1],t[0],t[4]):
        y,mon,day,ut=swe.revjul(x,swe.GREG_CAL)
        assert (y,mon,day)==(1631,10,25)
        mean=(ut+geo[0]/15)*60
        got['LAT'].append(mean+swe.time_equ(x)*1440)
        got['LMT'].append(mean)
        got['UTC_plus_8'].append((ut+8)*60)
    for k in got:
        assert all(abs(x-y)<0.1 for x,y in zip(got[k],m['minutes'][k])), (k,got[k])
    assert abs(attr[5]-m['true_alt_deg'])<0.01
    assert abs(attr[0]-m['magnitude'])<0.001
    def alt(x):
        p,_=swe.calc_ut(x,swe.SUN,swe.FLG_MOSEPH|swe.FLG_EQUATORIAL)
        return swe.azalt(x,swe.EQU2HOR,geo,0,15,p[:3])[1]
    lo,hi=t[0],t[4]
    assert alt(lo)>d['reported_alt_deg']>alt(hi)
    for _ in range(40):
        mid=(lo+hi)/2
        if alt(mid)>d['reported_alt_deg']: lo=mid
        else: hi=mid
    assert abs(((lo+hi)/2-t[0])*1440-m['height_inversion_minutes_after_max'])<0.1
    print('Swiss Ephemeris',swe.version,'Moshier local recomputation passed')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--audit', type=Path, default=ROOT/'docs/MING-ECLIPSE-OBSERVED-TIME-B1183.json')
    p.add_argument('--recompute', action='store_true')
    args=p.parse_args()
    a=json.loads(args.audit.read_text(encoding='utf-8'))
    checks=check(a)
    print(f'B1183: {len(checks)} evidence-scope and arithmetic checks passed')
    if args.recompute: recompute(a)
