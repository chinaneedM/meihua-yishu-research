"""Bounded date experiment for 1759. Historical local clocks are not inferred."""
import datetime as dt
import json
import math
import runpy
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
base=runpy.run_path(str(ROOT/'scripts/audit-shuntian-joseon-b1154.py'))
source=json.loads((ROOT/'docs/GIMYO-CORRECTION-B1160.json').read_text())
dates=[dt.date.fromisoformat(d) for m,k,d,gz in source['data']['derived']['days'] if k==1]
longitudes={'Beijing':116.4,'Hanyang':126.97}
nasa=[7*60+5,16*60+13,19]


def compare_ephemerides(date):
    import swisseph as swe
    import astronomy as ae
    from importlib.metadata import version
    assert version('pyswisseph')=='2.10.3.2' and version('astronomy-engine')=='2.1.19'
    jd=swe.julday(date.year,date.month,date.day,0)
    def longitude(t,planet):
        coords, flags=swe.calc_ut(t,planet,swe.FLG_MOSEPH)
        assert flags & swe.FLG_MOSEPH
        return coords[0]
    def elong(t):
        return (longitude(t,swe.MOON)-longitude(t,swe.SUN)+180)%360-180
    lo,hi=jd-2,jd+2
    assert -40<elong(lo)<0<elong(hi)<40
    for _ in range(48):
        mid=(lo+hi)/2
        if elong(mid)<0:
            lo=mid
        else:
            hi=mid
    assert abs(elong(mid))<1e-6
    match=ae.SearchMoonPhase(0,ae.Time(jd-2451545-5),10)
    assert match is not None
    other=match.ut+2451545
    return dict(date=date.isoformat(),swe=round((mid-jd)*1440,6),
                ae=round((other-jd)*1440,6),eq=round(swe.time_equ(mid)*1440,6),
                deltaT=round(swe.deltat(mid)*86400,3))


def projections(physical):
    results=[]
    for solver in ('swe','ae'):
        for site,lon in longitudes.items():
            for scale in ('mean','apparent'):
                # Use the same equation of time for the two UT solutions.
                clock=[round(t[solver]+4*lon+(t['eq'] if scale=='apparent' else 0),6)
                       for t in physical]
                for hour in [0,23]:
                    shift=[math.floor((v+(60 if hour==23 else 0))/1440) for v in clock]
                    heads=[d+dt.timedelta(days=f) for d,f in zip(dates,shift)]
                    sizes=[(b-a).days for a,b in zip(heads,heads[1:])]
                    results.append(dict(solver=solver,site=site,scale=scale,boundary=hour,
                                        clock=clock,day_shift=shift,months=sizes))
    return results


def impact():
    # Hold the hour branch fixed. Only the assigned lunar month and day differ.
    def label(i,n):
        return [2,i+1] if i<n else [3,i-n+1]
    out=[]
    for i in range(59):
        a,b=label(i,29),label(i,30)
        def chart(v,h):
            return base['number'](4,*v,h)
        out.append(dict(date=(dates[0]+dt.timedelta(days=i)).isoformat(),
                        A=a,B=b,sum_delta=sum(b)-sum(a),
                        differing_hours=sum(chart(a,h)!=chart(b,h) for h in range(1,13)),
                        at_noon=[chart(v,7) for v in [a,b]]))
    return out


def check(data,rerun=False):
    obs=data['physical']
    if rerun:
        for d,x in zip(dates,obs):
            fresh=compare_ephemerides(d)
            assert all(abs(fresh[k]-x[k])<.001 for k in ('swe','ae','eq','deltaT'))
    table=projections(obs)
    a=impact()
    mid=[r for r in table if not r['boundary']]
    tests=dict(
        anchors=[d.isoformat() for d in dates]==[r['date'] for r in obs]
                  ==['1759-02-27','1759-03-28','1759-04-27'],
        computed=table==data['projections'] and len(table)==16,
        phase_check=all(abs(t[k]-u)<1 for k in ('swe','ae') for t,u in zip(obs,nasa)),
        published=data['phase_UT_minutes']==nasa,
        midnight=all(r['months']==([29,30] if r['site']=='Beijing' else [30,29]) for r in mid),
        zistart=all(r['months']==[30,29] for r in table if r['boundary']==23),
        outer=all(r['day_shift'][0]==r['day_shift'][2]==0 for r in table),
        same_term=all(int((r['clock'][1]+60)//120)%12==0 for r in table),
        sensitivity=min(abs(r['clock'][1]-1440) for r in mid)>1,
        baseline=all([m,d]==v['A'] for (m,d,_,_),v in zip(source['data']['derived']['days'],a)),
        covered=a==data['impact'] and len(a)==59,
        seam=a[29]['A']==[3,1] and a[29]['B']==[2,30] and a[29]['sum_delta']==28,
        within=all(r['sum_delta']==-1 for r in a[30:]),
        pairs=sum(v['differing_hours'] for v in a)==360,
        same_first=sum(v['differing_hours'] for v in a[:29])==0,
        last=a[-1]['A']==[3,30] and a[-1]['B']==[3,29])
    assert all(tests.values()),tests
    return tests


if __name__=='__main__':
    record=json.loads((ROOT/'docs/GIMYO-NEW-MOONS-B1161.json').read_text())
    assert check(record['data'],'--ephemeris' in sys.argv)==record['review']['checks']
    print('B1161 PASS',len(record['review']['checks']))
