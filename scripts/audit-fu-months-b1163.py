"""Rebuild the dated comparison from month starts; do not infer personal usage."""
import datetime as dt
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
b=runpy.run_path(str(ROOT/'scripts/audit-shuntian-joseon-b1154.py'))
cycle=b['CYCLE']


def derive(printed):
    date=dt.date(1650,2,1)
    out=[]
    for offset,line in enumerate(printed):
        for i,tag in enumerate(line.split(),1):
            m=i-int(offset==0 and i>=12)
            leap=offset==0 and i==12
            size={'大':30,'小':29}[tag[2]]
            assert cycle[(date.toordinal()+1721425+49)%60]==tag[:2]
            out.append([date.isoformat(),1650+offset,m,leap,tag[:2],size])
            date+=dt.timedelta(days=size)
    return out


def contrasts(d):
    dates=derive(d['fu'])
    out=[]
    for date,m,leap,gz,size in d['qing']:
        fm=next(t for t in dates if t[0]==date)
        assert fm[4:]==[gz,size]
        fy,fn=fm[1]-1647,fm[2]
        out.append(dict(date=date,qing=[4,m,leap],fu=[fy,fn,fm[3]],gz=gz,days=size,
                        noon=[b['number'](y,n,1,7) for y,n in [(4,m),(fy,fn)]],
                        changed=sum(b['number'](4,m,k,h)!=b['number'](fy,fn,k,h)
                                    for k in range(1,size+1) for h in range(1,13))))
    return out


def check(d):
    heads=derive(d['fu'])
    a=contrasts(d)
    month_diff=lambda x,y:(cycle.index(y)-cycle.index(x))%60
    checks=dict(
        heads=len(heads)==25 and heads==d['heads'],
        internal=all(month_diff(x[4],y[4])==x[5] for x,y in zip(heads,heads[1:])),
        court=d['shilu']==['己酉','己卯',None,'戊寅'] and
              all(not g or g==a[i]['gz'] for i,g in enumerate(d['shilu'])),
        leap=next(r for r in heads if r[3])[:5]==['1650-12-23',1650,11,True,'庚辰'],
        spring=month_diff('己酉','己卯')==30 and month_diff('己酉','乙卯')==6,
        checkpoint=heads[-1][4:] == ['甲辰',30] and month_diff('甲辰','甲戌')==30,
        end=dt.date.fromisoformat(heads[-1][0])+dt.timedelta(days=30)==dt.date(1652,2,10),
        matrix=a==d['comparison'] and [x['changed'] for x in a]==[360,348,0,0],
        distinguish=[p['noon'] for p in a][1]==[[7,6,2],[6,5,1]],
        month_only=a[1]['fu'][0]==a[1]['qing'][0] and a[1]['fu'][1]!=a[1]['qing'][1],
        masking=a[2]['fu']!=a[2]['qing'] and a[2]['noon'][0]==a[2]['noon'][1],
        alternative=b['number'](4,3,1,7)!=b['number'](4,2,1,7))
    assert all(checks.values()),checks
    return checks


if __name__=='__main__':
    record=json.loads((ROOT/'docs/FU-MONTHS-B1163.json').read_text())
    assert check(record['data'])==record['review']['checks']
    print('B1163 PASS',len(record['review']['checks']))
