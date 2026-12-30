"""Test a conditional reading of a Joseon eclipse forecast, not a casting record.
Optional engines and versions are as in B1150. UT is counted in minutes from
1774-09-06 UT midnight. Negative values are intentional.
"""
import json
import sys
from pathlib import Path

SITES = {'Hanyang':(126.97,37.57), 'Beijing':(116.4,39.9)}
FILE = Path(__file__).resolve().parents[1]/'docs/GAPO-ECLIPSE-CLOCKS-B1152.json'


def calculate():
    import swisseph as sw
    import astronomy as ae
    from importlib.metadata import version
    assert version('pyswisseph') == '2.10.3.2' and version('astronomy-engine') == '2.1.19'
    flag = sw.FLG_MOSEPH
    t0 = sw.julday(1774,9,6,0.)
    start = ae.Time.Make(1774,9,5,0,0,0)
    def ae_min(t):
        return round((t.ut-(t0-2451545))*1440,5)
    def sw_min(j):
        return round((j-t0)*1440,5)
    gflag,g = sw.sol_eclipse_when_glob(t0-1,flag)
    global_ae = ae.SearchGlobalSolarEclipse(start)
    assert gflag & sw.ECL_ANNULAR and global_ae.kind == ae.EclipseKind.Annular
    def sep(t):
        lon = [sw.calc_ut(t,b,flag)[0][0] for b in [sw.MOON,sw.SUN]]
        return (lon[0]-lon[1]+180)%360-180
    lo,hi=t0,t0+0.25
    assert sep(lo)<0<sep(hi)
    for _ in range(40):
        mid=(lo+hi)/2
        if sep(mid)<0:
            lo=mid
        else:
            hi=mid
    out=dict(jd=t0, delta_t_seconds=round(sw.deltat(t0)*86400,3),
             global_peak=[sw_min(g[0]),ae_min(global_ae.peak)],
             conjunction=[sw_min(mid),ae_min(ae.SearchMoonPhase(0,start,3))])
    for site,(lon,lat) in SITES.items():
        kind,j,attrs=sw.sol_eclipse_when_loc(t0-1,(lon,lat,0),flag)
        a=ae.SearchLocalSolarEclipse(start,ae.Observer(lat,lon,0))
        assert kind & sw.ECL_PARTIAL and a.kind == ae.EclipseKind.Partial
        events=[j[1],j[0],j[4]]
        ae_events=[a.partial_begin,a.peak,a.partial_end]
        assert all(e.altitude>0 for e in ae_events)
        out[site]=dict(swe=[sw_min(t) for t in events],ae=[ae_min(e.time) for e in ae_events],
                       equation=[round(sw.time_equ(t)*1440,5) for t in events],
                       diameter=round(attrs[0],6),area=round(attrs[2],6),
                       ae_area=round(a.obscuration,6))
    return out


def projections(data):
    result = {}
    for site in SITES:
        loc=data[site]
        for clock,(longitude,_) in SITES.items():
            for scale in ['mean','apparent']:
                key=site+'/'+clock+'/'+scale
                result[key]={}
                for engine in ['swe','ae']:
                    # Keep the same clock correction for both sets of UT events.
                    x=[round(t+longitude*4+(eq if scale=='apparent' else 0),4)
                       for t,eq in zip(loc[engine],loc['equation'])]
                    lower=max(420-x[0],480-x[1])
                    upper=min(480-x[0],540-x[1])
                    result[key][engine]=dict(clock=x,
                        branches=[int((t+60)//120)%12+1 for t in x],
                        strict_pair=lower<=0<upper, common_shift=[round(lower,4),round(upper,4)])
    return result


def casts():
    return [[h,8,(16+h)%8 or 8,(16+h)%6 or 6] for h in (5,6,7)]


def check(data, rerun=False):
    d=data['events']
    if rerun:
        raw=calculate()
        for k in ['global_peak','conjunction']:
            assert max(abs(a-b) for a,b in zip(raw[k],d[k]))<.01
        for site in SITES:
            for key in ('swe','ae','equation'):
                assert max(abs(a-b) for a,b in zip(raw[site][key],d[site][key]))<.01
            for key in ('diameter','area','ae_area'):
                assert abs(raw[site][key]-d[site][key])<.0001
    p=projections(d)
    checks=dict(projections=p==data['projections'],
        same_event_two_engines=all(abs(a-b)<1 for s in SITES for a,b in zip(d[s]['swe'],d[s]['ae'])),
        different_peaks=all(d['Beijing'][k][1]<d['Hanyang'][k][1]<d['Hanyang'][k][2]<
                            d['global_peak'][i]<d['conjunction'][i] for i,k in enumerate(('swe','ae'))),
        published_reference=all(abs(d[k][i]-data['eclipsewise_ut'][k]) < 1
                                for k in ('global_peak','conjunction') for i in (0,1)),
        order=all(sorted(x[k]['clock'])==x[k]['clock'] for x in p.values() for k in ('swe','ae')),
        chen_ambiguity=all(p[s+'/Beijing/'+c][k]['strict_pair']
                           for s in SITES for c in ('mean','apparent') for k in ('swe','ae')),
        local_peak=all(p['Hanyang/Hanyang/'+c][k]['branches'][1]==6
                       for c in ('mean','apparent') for k in ('swe','ae')),
        near_8=p['Hanyang/Hanyang/mean']['swe']['clock'][0]<480<
               p['Hanyang/Hanyang/apparent']['swe']['clock'][0],
        different_fractions=all(d[s]['diameter']>d[s]['area']>.25 for s in SITES),
        calendar_input=casts()==data['formal'] == [[5,8,5,3],[6,8,6,4],[7,8,7,5]])
    assert all(checks.values()),checks
    return checks


if __name__=='__main__':
    print(check(json.loads(FILE.read_text())['data'],'--ephemeris' in sys.argv))
