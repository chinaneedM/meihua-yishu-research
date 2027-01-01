"""Reproduce restricted-order hypotheses from MH B1454. Bottom line first."""
import itertools
import runpy
from pathlib import Path

L = runpy.run_path(str(Path(__file__).with_name('check-qian-static-b1282.py')))['L']
by = {v:k for k,v in L.items()}
cases = [('归妹',1,5,'需'),('蒙',2,6,'颐'),('豫',1,5,'比'),('豫',3,6,'师'),('小畜',1,4,'夬')]

def expand(z):
    for cuts in itertools.combinations(range(1,6), len(z)-1):
        sizes = tuple(b-a for a,b in zip((0,)+cuts,cuts+(6,)))
        idx = ''.join(str(i+1)*v for i,v in enumerate(sizes))
        yield idx, by[''.join(c*v for c,v in zip(z,sizes))]

def test(case):
    h,a,b,target = case
    z = L[h][a-1:b]
    assert 4 <= len(z) <= 5
    results = dict(expand(z))
    assert len(results) == (10 if len(z)==4 else 5)
    fits = [idx for idx,res in results.items() if res==target]
    return dict(case=case,lines=z,overlap=by[z[:3]+z[-3:]],fits=sorted(fits),all=results)

def check():
    rows = [test(c) for c in cases]
    for i,row in enumerate(rows):
        others = [set(t['fits']) for j,t in enumerate(rows)
                  if i!=j and len(t['lines'])==len(row['lines'])]
        templates = set.intersection(*others)
        row['without'] = sorted({row['all'][z] for z in templates})
        row['common'] = sorted(templates.intersection(row['fits']))
    assert [t['common'] for t in rows]==[['122345']]*3+[['123334']]*2
    assert [len(t['without']) for t in rows]==[2,2,1,6,3]
    return rows

if __name__ == '__main__':
    for row in check():
        print(row['case'], row['overlap'], row['common'], row['without'])
