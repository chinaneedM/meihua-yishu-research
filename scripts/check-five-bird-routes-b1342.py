"""Which of five controlled readings have identical original trigrams and line?"""
import json
from itertools import product
from collections import Counter
from pathlib import Path

def stop(x,m):
    assert x > 0
    while x > m:
        x-=m
    return x

def calculate(n,h,d):
    u=stop(n,8)
    return [[u,v,stop(t,6)] for v,t in (
        (stop(n+h,8),n+h),(stop(u+h,8),u+h),
        (stop(h,8),n+h),(stop(h,8),u+h),(d,u+d+h))]

def check():
    distribution=Counter()
    first={}
    all_same=[]
    per_count=[]
    for n in range(1,25):
        hits=0
        for h,d in product(range(1,13),range(1,9)):
            rows=calculate(n,h,d)
            assert rows==calculate(n+24,h,d)
            u=rows[0][0]
            different_lower=u!=8
            different_line=(n-u)%6!=0
            shares_lower=d in (stop(h,8),stop(n+h,8))
            shares_line=d%6 in (0,(n-u)%6)
            k=(1+different_lower)*(1+different_line)+int(not(shares_lower and shares_line))
            assert k==len(set(map(tuple,rows)))
            distribution[str(k)]+=1
            first.setdefault(str(k),[n,h,d,rows])
            hits+=int(k==5)
            if k==1:
                all_same.append([n,h,d])
        per_count.append(hits)
    assert all_same==[[8,6,6]]
    assert first['5'][:3]==[9,1,1]
    assert sum(distribution.values())==2304 and sum(per_count)==1242
    return dict(distribution=dict(distribution),first=first,per_count=per_count,
                all_same=all_same,south=calculate(6,8,3))
if __name__=='__main__':
    p=Path(__file__).resolve().parents[1]/'docs/FIVE-ROUTES-WITNESS-SELECTION-B1342.json'
    assert check()==json.loads(p.read_text())['data']['domain']
    print('PASS 2304 cases and period controls')
