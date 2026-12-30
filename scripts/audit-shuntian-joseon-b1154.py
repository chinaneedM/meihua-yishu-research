"""Paired historical clock labels. No astronomy packages or historical offset fitted."""
import json
import re
import runpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
base=runpy.run_path(str(ROOT/'scripts/audit-joseon-almanacs-b1151.py'))
source=json.loads((ROOT/'docs/JOSEON-ALMANACS-B1151.json').read_text())
CYCLE=base['CYCLE']


def parse(s):
    m=re.fullmatch(r'(\d+)(..)(夜?.[初正][初一二三])(-|\d+)',s)
    day,gz,clock,fen=m.groups()
    assert gz in CYCLE and (fen=='-' or 0<int(fen)<15)
    return int(day),gz,base['minute'](clock)+(int(fen) if fen!='-' else 0),fen!='-'


def number(y,m,d,h):
    a=y+m+d
    b=a+h
    return [a%8 or 8,b%8 or 8,b%6 or 6]


def compare(year, readings):
    rows=base['derive'](source['data'])
    korean=[r for r in rows if r['year']==year]
    assert len(korean)==len(readings)
    pairs=[]
    for r,s in zip(korean,readings):
        day,tag,tm,hasfen=parse(s)
        dd=r['day']-day
        assert abs(dd)<=1 and CYCLE[(CYCLE.index(tag)+dd)%60]==r['gz']
        kt=base['minute'](r['clock'])+(r['fen'] or 0)
        f,g=hasfen,r['fen'] is not None
        diff=1440*dd+kt-tm
        # Conditional envelope: an omitted integer minute may be any offset 0..14.
        hr=lambda v:int((v+60)//120)%12+1
        pairs.append(dict(term=r['term'],qing=s,local_day=r['day'],local_gz=r['gz'],
            shuntian_min=tm,joseon_min=kt,day_delta=dd,hour_pair=[hr(tm),hr(kt)],
            minute_delta=diff,explicit=f and g,
            interval=[diff-(0 if f else 14),diff+(0 if g else 14)]))
    return pairs


def check(data):
    rows=compare(1772,data['readings'])
    explicit=[r for r in rows if r['explicit']]
    changed=[r['term'] for r in rows if r['hour_pair'][0]!=r['hour_pair'][1]]
    checks=dict(pairs=rows==data['pairs'] and len(rows)==24,
        explicit=len(explicit)==20 and all(r['minute_delta']==42 for r in explicit),
        grid=all(r['minute_delta']==42 for r in rows),
        interval=all(r['interval'][0]<=42<=r['interval'][1] for r in rows),
        calendar=[r['term'] for r in rows if r['day_delta']]==['大寒'],
        same_hour=rows[-1]['hour_pair']==[1,1] and rows[-1]['day_delta']==1,
        change=changed==data['hour_changes'] and rows[7]['hour_pair']==[12,1],
        annual=all(r['day_delta']==0 for r in rows[:-1]),
        small_full=[number(5,4,18,h) for h in (12,1)]==[[3,7,3],[3,4,4]],
        great_cold=[number(5,12,d,1) for d in (27,28)]==[[4,5,3],[5,6,4]],
        # A 42 minute eastward change cannot equal a full 1 hour zone shift.
        longitude=42/4==10.5 and abs((126.97-116.4)*4-42-.28)<1e-8)
    assert all(checks.values()), checks
    return checks


if __name__=='__main__':
    path=ROOT/'docs/SHUNTIAN-JOSEON-DATES-B1154.json'
    print(check(json.loads(path.read_text())['data']))
