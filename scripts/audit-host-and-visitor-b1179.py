"""Audit conditional equalities for two people at a single time. No case outcomes."""
from pathlib import Path
from itertools import combinations, product
from collections import Counter
from hashlib import sha256
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
prev = runpy.run_path(str(ROOT/'scripts/audit-age-and-person-year-b1178.py'))
load, charts = prev['load'], prev['charts']


def compute():
    # Equalities within each formula; no cross-method tie assumed.
    pool = [charts(5,a,19,9,1) for a in range(1,25)]
    pairs = Counter(both=0)
    for left, right in combinations(pool,2):
        f,k,t = [x==y for x,y in zip(left,right)]
        if not t:
            raise ValueError((left,right))
        pairs['both' if f and k else 'F' if f else 'K' if k else 'neither'] += 1
    rows = {str(a):charts(5,a,19,9,1) for a in (29,37,41,53)}
    return dict(example_rows=rows,classes=[len({tuple(z[i]) for z in pool}) for i in range(3)],
                pairs=dict(pairs))


def verify(data):
    # Fixing month/day and hour loses no difference term in the within-method comparison.
    for y,e in product(range(1,13),(-1,0,1)):
        pool = [charts(y,a,19,9,e) for a in range(1,49)]
        for i,j in combinations(range(len(pool)),2):
            actual = [x==z for x,z in zip(pool[i],pool[j])]
            if actual != [(j-i)%8==0,(j-i)%12==0,True]:
                raise ValueError((y,e,i,j))
    # Vary the date sum over its 24 residues and all hours, in addition to the general proof.
    for md,h in product(range(2,26),range(1,13)):
        pool = [charts(5,a,md,h,1) for a in range(1,25)]
        if [len({tuple(z[i]) for z in pool}) for i in range(3)] != [8,12,1]:
            raise ValueError((md,h))
    report = compute()
    rows = report['example_rows']
    files = dict(load(1178)['data']['files'])
    files.pop('k36.jpg')
    files.update({'book.pdf':load(1165)['data']['pdf'],'w.pdf':load(959)['originals']['f10']})
    correction = data['correction']
    tests = {
        'source_identity':data['files']==files,
        'old_location':load(1173)['data']['negative_controls'][0]==correction['supersedes'],
        'new_location':correction['head']==15 and correction['list']==16 and correction['continuation']==17,
        'same_example':rows['29']==load(1178)['data']['examples'][0],
        'report_matches':data['calculation']==report,
        'capacities':report['classes']==[8,12,1],
        'pairs':report['pairs']=={'both':0,'F':24,'K':12,'neither':240},
        'first_age_repeat':next(i for i in range(1,25) if rows['29']==charts(5,29+i,19,9,1))==24,
        'eight_only':rows['29'][0]==rows['37'][0] and rows['29'][1]!=rows['37'][1],
        'twelve_only':rows['29'][1]==rows['41'][1] and rows['29'][0]!=rows['41'][0],
        'twenty_four':rows['29']==rows['53'],
        'no_hour_change_inscribed':data['explicit_change_of_hour'] is None,
        'observed_outcomes':data['observed_outcomes']==[],
    }
    if not all(tests.values()):
        raise ValueError([k for k,v in tests.items() if not v])
    return tests


if __name__=='__main__':
    receipt=load(1179)
    d=receipt['data']
    tests=verify(d)
    if tests!=receipt['review']['checks']:
        raise ValueError('test receipt')
    n=0
    if len(sys.argv)==3 and sys.argv[1]=='--directory':
        for name,meta in d['files'].items():
            if sha256((Path(sys.argv[2])/name).read_bytes()).hexdigest()!=meta['sha256']:
                raise ValueError(name)
            n+=1
    elif len(sys.argv)!=1:
        raise SystemExit('usage: audit-host-and-visitor-b1179.py [--directory DIR]')
    print(f'B1179 PASS {len(tests)} checks, {n} source hashes, 276 distinct pairs within 24 age classes')
