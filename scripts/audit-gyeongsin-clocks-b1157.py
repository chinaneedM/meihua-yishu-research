"""Date labels, astronomy and historical comparison are separately reproducible."""
import datetime as dt
import json
import runpy
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
prev = runpy.run_path(str(ROOT/'scripts/audit-three-calendars-b1155.py'))
sun = prev['k']['BASE']
report = json.loads((ROOT/'docs/GYEONGSIN-MEMORIAL-B1156.json').read_text())['data']
obs = {r['term']:r for r in report['analysis']['pairs']}
terms = {'小暑':105,'霜降':210,'立春':315}
scale_names = ('mean','apparent')


def candidates(rows):
    # Seek the sexagenary day within a fixed 31-day window about the season.
    result = []
    seeds = ['1800-07-07','1800-10-23','1800-10-23','1801-02-04']
    for seed, r in zip(seeds, rows):
        anchor = dt.date.fromisoformat(seed)
        gz = sun['CYCLE'][sun['KR'].index(r['kr'])]
        dates = [anchor+dt.timedelta(days=i) for i in range(-15,16)]
        match = [d for d in dates if sun['CYCLE'][(d.toordinal()+1721425+49)%60]==gz]
        assert len(match)==1
        result.append([gz,match[0].isoformat()])
    return result


def physical(rows):
    dates = candidates(rows)
    return {name:sun['compute'](dt.date.fromisoformat(dates[i][1]),degree)
            for (name,degree),i in zip(terms.items(),[0,1,3])}


def evaluate(cache, omit=False):
    train = [r for r in prev['local_rows']() if r['fen'] is not None]
    out = []
    for name in terms:
        row = obs[name]
        q,k = row['qing'],row['hyang']+1440*row['day_delta']
        modern = cache[name]['minutes_from_local_midnight']
        # Correct both sites using the SAME early Hanyang residual.
        # Training never uses the 1800 pairs. This is a transfer assumption.
        early = [r for r in train if r['term']==name and (not omit or r['year']!=omit)]
        for scale in scale_names:
            key='Hanyang.'+scale
            bias = st.mean(r['residual'][key] for r in early)
            s,c = modern['Beijing'][scale],modern['Hanyang'][scale]
            raw = [q-s,q-c,k-c]
            corrected = [v-bias for v in raw]
            preferred = lambda v: 'S' if abs(v[0])<abs(v[1]) else ('C' if abs(v[0])>abs(v[1]) else '?')
            out.append(dict(term=name,scale=scale,years=[r['year'] for r in early],
                bias=round(bias,5),raw=[round(z,5) for z in raw],
                corrected=[round(z,5) for z in corrected],
                closer_raw=preferred(raw),closer_corrected=preferred(corrected),
                projected_day=int(c//1440),branch=int((c+60)//120)%12+1))
    return out


def check(d, rerun=False):
    rows,cache=d['labels'],d['physical']
    calc=evaluate(cache)
    dates=candidates(rows)
    if rerun:
        fresh=physical(rows)
        for term in terms:
            assert abs(fresh[term]['ut_jd']-cache[term]['ut_jd'])<1e-6
            assert abs(fresh[term]['ae_minus_swe_s']-cache[term]['ae_minus_swe_s'])<.1
            for city, values in fresh[term]['minutes_from_local_midnight'].items():
                for scale,v in values.items():
                    assert abs(v-cache[term]['minutes_from_local_midnight'][city][scale])<.01
    checks = dict(
        labels=[(r['month'],r['day']) for r in rows]==[(5,16),(9,6),(9,7),(12,21)],
        dates=dates==d['matches']==[['丁酉','1800-07-07'],['乙酉','1800-10-23'],
                                    ['丙戌','1800-10-24'],['己巳','1801-02-04']],
        minute_cap=max(abs(x['ae_minus_swe_s']) for x in cache.values())<24,
        records=calc==d['results'],
        no_leak=all(max(a['years'])<=1774 for a in calc),
        clock_changed=[a['projected_day'] for a in calc]==[0,0,0,1,0,0],
        branches=[a['branch'] for a in calc]==[11,11,1,1,8,8],
        raw=''.join(a['closer_raw'] for a in calc)=='CCCCCC',
        calibrated=''.join(a['closer_corrected'] for a in calc)=='CCSSCC',
        robustness=all(''.join(a['closer_corrected'] for a in evaluate(cache,y))=='CCSSCC'
                       for y in (1772,1773,1774)),
        transfer=all(abs(a['corrected'][2])<10 for a in calc),
        frost=all(abs(a['corrected'][0])<8 and abs(a['corrected'][1])>30
                  for a in calc if a['term']=='霜降'),
        midnight=cache['霜降']['minutes_from_local_midnight']['Hanyang']['apparent']>1441,
        crossing=all(abs(r['raw'][0]-r['raw'][1]-42.28)<1e-5 for r in calc))
    assert all(checks.values()), checks
    return checks


if __name__=='__main__':
    payload=json.loads((ROOT/'docs/GYEONGSIN-CLOCKS-B1157.json').read_text())
    assert check(payload['data'],'--ephemeris' in sys.argv)==payload['review']['checks']
    print('B1157 PASS',len(payload['review']['checks']))
