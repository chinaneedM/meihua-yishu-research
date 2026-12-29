"""Formal identifiability only. No prediction or physical clock selection."""
from itertools import combinations, product
BRANCHES='子丑寅卯辰巳午未申酉戌亥'
DAY=(1,4,2,2,4,3,3,4,0,0,4,1)
BODY=(0,0,3,2,2,1,4,4)
CLASS=('宜','宜','不宜','未列','不宜')
expected=[(12,96,0,0,0),(4,32,52,24,28),(0,0,78,38,40),(4,32,52,28,24),(0,0,78,38,40),(0,0,76,36,40),(4,32,48,24,24),(0,0,76,36,40),(0,0,78,38,40),(4,32,52,28,24),(0,0,78,38,40),(4,32,52,24,28)]
for k,target in enumerate(expected):
    pairs=[((b-DAY[d])%5,(b-DAY[(d+k)%12])%5) for d,b in product(range(12),BODY)]
    same=sum(a==b for a,b in pairs)
    diff=sum(CLASS[a]!=CLASS[b] for a,b in pairs)
    opp=sum({CLASS[a],CLASS[b]}=={'宜','不宜'} for a,b in pairs)
    assert (sum(DAY[d]==DAY[(d+k)%12] for d in range(12)),same,diff,opp,diff-opp)==target
assert [BRANCHES[d]+BRANCHES[(d+1)%12] for d in range(12) if DAY[d]==DAY[(d+1)%12]]==['寅卯','巳午','申酉','亥子']
assert len(set(DAY))==5
assert len({(DAY[d],DAY[(d+1)%12]) for d in range(12)})==12
for b in range(5):
    assert len({CLASS[(b-e)%5] for e in range(5)})==3
for b,c in combinations(range(5),2):
    assert len({(CLASS[(b-e)%5],CLASS[(c-e)%5]) for e in range(5)})==5
probes=list(product(range(2),range(5)))
def signatures(ps):
    return {tuple(CLASS[(b-DAY[(d+offset)%12])%5] for offset,b in ps) for d in range(12)}
assert all(len(signatures(ps))<12 for n in range(1,4) for ps in combinations(probes,n))
assert all(len(signatures([(0,a),(0,b),(1,c),(1,d)]))==12 for a,b in combinations(range(5),2) for c,d in combinations(range(5),2))
print('PASS: 12 shifts, branch aliases, 10 two-element codes, minimum 4 fixed probes across two days.')
