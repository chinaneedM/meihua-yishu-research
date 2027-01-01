"""Rebuild from the eight bottom-to-top line triples. No case database."""
from itertools import product
from collections import defaultdict, Counter

TRI = '乾兑离震巽坎艮坤'
# Each index lists its phase, in generating order wood, fire, earth, metal, water.
PHASE = (3,3,1,0,0,4,2,2)


def rev(after, j):
    # index 0 is 111. In zero-based order, the lowest line has weight four.
    return after ^ (4 >> j)


def project(calendar):
    rows = defaultdict(set)
    for a,h in product(range(1,25) if calendar else range(1,9), range(1,13)):
        for b in ([a+h] if calendar else range(1,9)):
            i = ((b if calendar else a+b+h)-1)%6
            trigrams = [(a-1)%8,(b-1)%8]
            side = int(i<3)
            u = trigrams[side]
            r = (PHASE[u]-PHASE[trigrams[1-side]])%5
            trigrams[side] = rev(u,i%3)
            rows[tuple(trigrams)+(side,h)].add((i+1,u,r))
    return rows


def check():
    d,t = project(False),project(True)
    assert len(t)==288 and all(len(c)==1 for c in t.values())
    assert Counter(map(len,d.values()))=={1:640,2:64}
    relations = Counter()
    for (upper,lower,side,h),cs in d.items():
        if len(cs)!=2:
            continue
        g = (upper,lower)[side]
        (i,u,r),(j,v,s) = sorted(cs)
        assert (g,u,v) in {(3,1,2),(7,5,6)}
        assert j==i+1 and i in (2,5) and r!=s
        relations[''.join(map(str,sorted((r,s))))]+=1
    assert sum(relations.values())==64
    # Reverse test independent of the fixed body and hour.
    classes = [[(rev(g,j)+1-(j+1))%6 for j in range(3)] for g in range(8)]
    assert [i for i,v in enumerate(classes) if len(set(v))<3]==[3,7]
    return dict(relations=dict(relations),classes=classes,calendar=len(t),direct=len(d))


if __name__=='__main__':
    print(check())
