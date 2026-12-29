from itertools import product
from collections import Counter
B=(7,3,5,1,6,2,4,0)
def row(u,l,m):
    p=B[l-1]|(B[u-1]<<3); q=p^(1<<(m-1))
    slots=(u,l,B.index((p>>2)&7)+1,B.index((p>>1)&7)+1,B.index(q>>3)+1,B.index(q&7)+1)
    s=sum(slots); f=s-(u if m<=3 else l); d=sum(set(slots))
    assert s>f>=d
    assert (f==d)==(len(set(slots))==5)
    return s,f,d,len(set(slots)),s-d
rows=list(product(range(1,9),range(1,9),range(1,7)))
for R,n,distinct,common in [(rows,384,{2:20,3:56,4:184,5:124},24),([r for r in rows if r[1]%2==r[2]%2],192,{2:10,3:28,4:92,5:62},22)]:
    a=[row(*r) for r in R]; supports=[set(x[i] for x in a) for i in range(3)]
    assert len(a)==n and Counter(x[3] for x in a)==distinct
    assert len(set.intersection(*supports))==common
    assert (min(x[4] for x in a),max(x[4] for x in a))==(1,32)
    assert min(supports[0])==7 and max(supports[0])==47
    assert not supports[1]-supports[0]-supports[2]
    assert supports[2]-supports[0]-supports[1]=={3,4}
    if n==192:
        assert supports[0]==set(range(7,48))-{13,43,45}
        assert supports[0]-supports[1]-supports[2]=={40,41,42,44,46,47}
assert [row(*r)[:3] for r in [(4,3,3),(6,5,5),(5,4,2)]]==[(22,18,14),(29,24,24),(31,26,26)]
print('PASS: 384/192 domains, operator supports, three house profiles.')
