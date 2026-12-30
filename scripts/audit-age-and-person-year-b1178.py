"""Age as lower trigram vs a conditional birth-branch substitution. Pure structural test."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
PREV = runpy.run_path(str(ROOT/'scripts/audit-person-year-b1173.py'))
load = PREV['load']
positions = PREV['POSITIONS']


def r(x,n):
    return (x-1) % n+1


def charts(y,a,md,h,e):
    s = y+md
    b = r(y-a+e,12)
    p = b+md
    f = [r(s,8),r(a,8),r(r(s,8)+r(a,8)+h,6)]
    return [f,positions(p,h),positions(s,h)]


def counts(e):
    # Multiplicity is exact for the rectangular label set, not a real calendar.
    weights = Counter(m+d for m in range(1,13) for d in range(1,31))
    out = [0]*10
    for y,a,md,h in product(range(1,13),range(1,25),weights,range(1,13)):
        b = r(y-a+e,12)
        f,k,t = charts(y,a,md,h,e)
        fk = f[:2]==k[:2]
        abc = fk and k[:2]==t[:2]
        if (f[2]-k[2])%2 != e%2 or fk!=abc or ((k==t)!=(y==b)):
            raise ValueError((y,a,md,h,e))
        n = weights[md]
        for i,hit in enumerate((True,fk,f[2]==k[2],f==k,abc,f[2]==k[2]==t[2],f==k==t,
                                 f==t,k==t,f[2]%2==k[2]%2)):
            if hit:
                out[i]+=n
    return dict(zip(('size','FK_primary','FK_moving','FK_full','all_primary','all_moving',
                     'all_full','FT_full','KT_full','FK_same_parity'),out))


def compute():
    return {str(e):counts(e) for e in (1,0,-1)}


def check(d,grid):
    orig = load(1025)['calculation']
    y,m,day = orig['date_inputs']
    h = orig['printed']['total']-orig['printed']['upper']-orig['printed']['lower']
    v = charts(y,orig['age'],m+day,h,1)
    k36 = next(x for x in load(1173)['data']['keio'] if x['physical']==36)
    example = charts(5,25,19,9,1)
    counter = charts(5,36,19,4,0)
    tests = {
        'same_witnesses':d['files']=={'furu.pdf':load(1025)['witnesses']['Furu'],'k36.jpg':k36},
        'printed':(y,m,day,h,orig['age'])==(5,3,16,9,29) and
                  v[0]==[orig['printed'][x] for x in ('upper','lower','move')],
        'year_input':PREV['inputs'](5,29)[1]==1 and v[1]==[4,5,5],
        'ordinary':v[2]==[8,1,3],
        'match_saved':d['examples']==[v,example,counter] and d['grid']==grid,
        'same_primary':example==[[8,1,6],[8,1,3],[8,1,3]],
        'counterexample':counter==[[8,4,4]]*3,
        'size':all(c['size']==1244160 for c in grid.values()),
        'odd_offsets':all(grid[e]['FK_same_parity']==grid[e]['FK_moving']==grid[e]['FK_full']==0
                          for e in ('1','-1')),
        'zero_offset':grid['0']['FK_same_parity']==1244160 and grid['0']['FK_moving']==414720
                      and grid['0']['FK_full']==7665 and grid['0']['all_full']==4630,
        'ties':all(c['FK_primary']==c['all_primary']==21600 for c in grid.values()),
        'year_match':all(c['KT_full']==c['size']//12 for c in grid.values()),
        'period':all(charts(y,a,19,9,e)==charts(y,a+24,19,9,e)
                     for y,a,e in product(range(1,13),range(1,25),(-1,0,1))),
    }
    if not all(tests.values()):
        raise ValueError([k for k,v in tests.items() if not v])
    return tests


if __name__=='__main__':
    receipt=load(1178)
    d=receipt['data']
    tests=check(d,compute())
    if receipt['review']['checks']!=tests:
        raise ValueError('test receipt')
    n=0
    if len(sys.argv)==3 and sys.argv[1]=='--directory':
        for name,meta in d['files'].items():
            if sha256((Path(sys.argv[2])/name).read_bytes()).hexdigest()!=meta['sha256']:
                raise ValueError(name)
            n+=1
    elif len(sys.argv)!=1:
        raise SystemExit('usage: audit-age-and-person-year-b1178.py [--directory DIR]')
    print(f'B1178 PASS {len(tests)} checks, {n} source hashes, 3 x 1244160 weighted label combinations')
