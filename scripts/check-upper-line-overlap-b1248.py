"""B1248: recompute using literal line bits; compare with B1246 only after enumeration."""
from itertools import product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]


def derive():
    # bottom to top. 1 is yang.
    selected = []
    for digits in product('01', repeat=6):
        x = ''.join(digits)
        for i in range(6):
            u, v = (x[:3], x[3:]) if i < 3 else (x[3:], x[:3])
            if v not in ('001','000'):
                continue
            u2 = ''.join(str(1-int(c)) if j == i%3 else c for j,c in enumerate(u))
            locations = (u,x[1:4],x[2:5],u2)
            if {'101','011'} <= set(locations):
                selected.append([x,i+1,locations.index('101'),locations.index('011')])
    assert len(selected)==10 and all(row[1]>3 for row in selected)
    assert sum(row[3]==1 for row in selected)==5
    assert sum(row[2]==2 for row in selected)==4
    assert sum(row[3]==2 for row in selected)==1
    return selected


def check():
    rows = derive()
    lookup=runpy.run_path(str(ROOT/'scripts/audit-month-body-b973.py'))['lines']()
    assert lookup['艮']=='001001' and lookup['巽']=='011011'
    p, = (ROOT/'docs').glob('*-B1246.json')
    older=json.loads(p.read_bytes())['data']['audit']['basic']
    assert sorted([lookup[n],i,s.index('離'),s.index('巽')] for n,i,_,s,_,_ in older)==rows
    return rows


if __name__=='__main__':
    print('PASS',len(check()),'of 384 states, split 5+4+1')
