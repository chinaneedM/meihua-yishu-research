"""Verify the 1759 lunar-month sequence. Do not reconstruct a missing edition."""
import datetime as dt
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CYCLE=runpy.run_path(str(ROOT/'scripts/audit-solar-labels-b1150.py'))['CYCLE']


def derive(index):
    result=[]
    errors=[]
    seen={}
    for k, rows in index.items():
        m=int(k)
        start=dt.date(1759,2,27)+dt.timedelta(days=len(result))
        for day, tag, page in rows:
            d=start+dt.timedelta(days=day-1)
            key=(m,day)
            expected=CYCLE[(d.toordinal()+1721425+49)%60]
            raw=tag.split('[')[0]
            corrected=tag.split('[')[-1].rstrip(']')
            if raw!=expected:
                errors.append([m,day,page,tag,expected])
            assert corrected==expected
            if key not in seen:
                result.append([m,day,d.isoformat(),expected])
            seen.setdefault(key,[]).append(page)
    return dict(days=result,variants=errors,repeated=[[m,d,p] for (m,d),p in seen.items() if len(p)>1])


def check(data):
    idx=data['index']
    result=derive(idx)
    ledger={(m,d):tag for m,d,date,tag in result['days']}
    months=[max(d for m,d in ledger if m==i) for i in (2,3,4)]
    printed=data['printed']
    checks=dict(
        rows=[len(r) for r in idx.values()]==[29,33,29],
        actual=len(ledger)==88 and months==[29,30,29],
        full_days=all(sorted({r[0] for r in idx[str(m)]})==list(range(1,n+1))
                      for m,n in zip((2,3,4),months)),
        repeats=[row[:2] for row in result['repeated']]==[[3,16],[3,26],[3,27]],
        chain=result==data['derived'],
        witnesses=all(ledger[m,d]==g for m,d,g in printed),
        day2=ledger[3,1]=='辛巳' and ledger[3,2]=='壬午',
        month_boundary=ledger[2,29]=='庚辰' and ledger[3,30]=='庚戌',
        original=result['variants']==[[2,29,'194a','庚戌[庚辰]','庚辰'],
                                     [3,16,'106a','丙午[丙申]','丙申']],
        corrections=all((CYCLE.index(right)-CYCLE.index(raw[:2]))%60 not in (1,59)
                        for _,_,_,raw,right in result['variants']),
        difference=(CYCLE.index('辛亥')-CYCLE.index('壬子'))%60==59,
        frames=len({v['sha256'] for v in data['files']})==10,
        no_missing_edition=data['old_print'] is None and data['revised_print'] is None)
    assert all(checks.values()),checks
    return checks


if __name__=='__main__':
    rec=json.loads((ROOT/'docs/GIMYO-CORRECTION-B1160.json').read_text())
    assert check(rec['data'])==rec['review']['checks']
    print('B1160 PASS',len(rec['review']['checks']))
