"""Verify two almanac date chains independently of the name of a solar term."""
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
p=runpy.run_path(str(ROOT/'scripts/audit-three-calendars-b1155.py'))
source=json.loads((ROOT/'docs/THREE-CALENDARS-B1155.json').read_text())['data']
number=p['base']['number']
cycle=p['base']['CYCLE']


def check(data):
    event=p['compare'](source)[48]
    assert event==source['rows'][48]
    a,b=data['chains']
    def verify(c,year_entry):
        day,tag,t,fen=p['base']['parse'](year_entry)
        m,d,gz,code=c['recap']
        return (m,d,gz)==tuple(c['day_page'])==(12,day,tag) and fen and (
            p['k']['minute'](code)==t//15*15 and t%15==c['annual_fen'])
    # The two printed recaps give the quarter only. Do not impute zero fen.
    start=cycle.index('乙酉')
    date=p['local_rows']()[48]
    phys=p['base']['source']['data']['physical'][48]
    sites=phys['minutes_from_local_midnight']
    diff=sites['Beijing']['mean']*60
    tests=dict(
        event=event['year']==1773 and event['ordinal']==25 and event['term']=='立春',
        printed=verify(a,event['S']) and verify(b,event['K']) and event['C_eq_K'],
        quarters=event['S']=='23丁未夜子初二8' and event['K']=='24戊申子正一5',
        cycle=[cycle[(start+d-1)%60] for d in (23,24,31)]==['丁未','戊申','乙卯'],
        month=date['month_position']==13 and date['date']=='1774-02-04' and
              p['k']['YEARS'][1773][-1]==30,
        time=1440+20-(23*60+38)==event['SC']==42 and not event['hour_step'],
        recap_precision=1440+15-(23*60+30)==45 and 45+5-8==42,
        date_sensitivity=[number(6,12,d,1) for d in (23,24)]==[[1,2,6],[2,3,1]],
        competing_month=[number(6,1,d,1) for d in (23,24)]==[[6,7,1],[7,8,2]],
        cross_sources=all(r['unit']=='刻' for r in data['other_months']),
        ephemeris=phys==data['projection'] and sites['Beijing']['apparent']<0<
                  sites['Beijing']['mean']<1 and sites['Hanyang']['apparent']>0,
        sensitive=0<diff<15 and 0<diff+phys['ae_minus_swe_s']<4,
        checksums=len(set(r['sha256'] for r in data['views']))==len(data['views'])==9)
    assert all(tests.values()),tests
    return tests


if __name__=='__main__':
    record=json.loads((ROOT/'docs/LICHUN-RECAP-B1158.json').read_text())
    assert record['review']['checks']==check(record['data'])
    print('B1158 PASS',len(record['review']['checks']))
