"""Independent finite-model enumeration; not a historical calendar or predictive model."""
from collections import Counter
D=1440; P=24*D

def f(x):
    s,t=divmod(x%P,D); h=t//120+1
    return (s%8 or 8,(s+h)%8 or 8,(s+h)%6 or 6)

C=[f(x) for x in range(P)]
assert len(set(C))==192
for g in (120,60,30,15,1):
    signatures=set()
    for r in range(g):
        orbit=list(range(r,P,g)); arr=[C[x] for x in orbit]; n=len(arr)
        nxt=None; gap=[0]*n
        for j in range(2*n-1,-1,-1):
            i=j%n
            if arr[(i+1)%n][0]!=arr[i][0]: nxt=j+1
            if j<n:
                assert nxt is not None
                gap[i]=nxt-j
        for i,x in enumerate(orbit):
            signatures.add((arr[i],gap[i]))
    assert len(signatures)==P//g
    hist=Counter(C[x] for x in range(0,P,g))
    assert Counter(hist.values())==Counter({120//g:96,240//g:96})
    print('GRID',g,'signatures',len(signatures),'chart_fiber_hist',sorted(Counter(hist.values()).items()))
branch=[C[x] for x in range(0,P,120)]; bad=[]; good=[]
for k in range(len(branch)):
    m={}; ok=True
    for i,c in enumerate(branch):
        d=branch[(i+k)%len(branch)]
        if c in m and m[c]!=d: ok=False;break
        m[c]=d
    (good if ok else bad).append(k)
assert good==list(range(0,288,12))
print('BRANCH SHIFTS',len(good),len(bad))
witnesses={}
for k in range(1,D):
    if k%120:
        candidates=[(0,i) for i in range(1,120)]
    else:
        candidates=[(8*D+120*i,120*(i+8)) for i in range(4)]
    for a,b in candidates:
        if C[a]==C[b] and C[(a+k)%P]!=C[(b+k)%P]:
            witnesses[k]=(a,b);break
    else: raise AssertionError(k)
for k in range(P):
    q,r=divmod(k,D)
    if r:
        a,b=witnesses[r];assert C[a]==C[b] and C[(a+k)%P]!=C[(b+k)%P]
    else:
        for x,(u,l,m) in enumerate(C):
            assert C[(x+k)%P]==((u+q)%8 or 8,(l+q)%8 or 8,(m+q)%6 or 6)
print('MINUTE SHIFTS',24,P-24)
a=11*120;b=8*D+3*120
assert (C[a],C[b],C[(a+120)%P],C[(b+120)%P])==((8,4,6),(8,4,6),(1,2,2),(8,5,1))
print('EXAMPLE',C[a],C[b],C[(a+120)%P],C[(b+120)%P])
