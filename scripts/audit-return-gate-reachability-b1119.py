from collections import Counter
from itertools import product
names='乾兑离震巽坎艮坤'
nums=(7,3,5,1,6,2,4,0)
elements=(0,0,3,2,2,1,4,4)
def row(u,l,m):
    p=nums[l]|(nums[u]<<3); q=p^(1<<(m-1)); body=u if m<=3 else l
    roles=(l if m<=3 else u,nums.index((p>>2)&7),nums.index((p>>1)&7),nums.index(q&7 if m<=3 else (q>>3)&7))
    e=elements[body]
    s=any((elements[x]+1)%5==e for x in roles)
    h=any(elements[x]==e for x in roles)
    return (s,h),roles,body
A=list(product(range(8),range(8),range(1,7)))
R=[(u,l,m) for u,l,m in A if (l+1)%2==m%2]
def stats(a):
    rows=[row(*x) for x in a]
    return Counter(''.join(str(int(z)) for z in r[0]) for r in rows),sum(r[0][1] and r[2] not in r[1] for r in rows)
assert len(A)==384 and len(R)==192
assert stats(A)==({'01':159,'10':92,'11':89,'00':44},100)
assert stats(R)==({'01':77,'10':43,'11':47,'00':25},50)
pairs=[]
for n,t in product(range(1,25),range(1,5)):
    u,l=(n-1)%8,(n+t-1)%8
    m,k=(n+t-1)%6+1,(n+t+7)%6+1
    if (m<=3)==(k<=3):
        a,b=row(u,l,m),row(u,l,k)
        assert a[1][:3]==b[1][:3] and a[2]==b[2]
        pairs.append((n,t,u,l,m,k,a,b))
assert len(pairs)==32
assert sum(a[0]!=b[0] for *_,a,b in pairs)==15
assert sum(a[0][0]!=b[0][0] for *_,a,b in pairs)==7
assert sum(a[0][1]!=b[0][1] for *_,a,b in pairs)==9
assert [(n,t) for n,t,*_,a,b in pairs if any(a[0])!=any(b[0])]==[(21,4),(24,4)]
print('PASS: 384/192 structures; 32 pairs; 15 gate changes, 2 union changes.')
