from itertools import product
B=(7,3,5,1,6,2,4,0); E=(0,0,3,2,2,1,4,4)
def row(u,l,m):
    p=B[l]|B[u]<<3; q=p^(1<<(m-1)); body=u if m<=3 else l; use=l if m<=3 else u
    roles=(use,B.index((p>>2)&7),B.index((p>>1)&7),B.index(q&7 if m<=3 else q>>3))
    K=any((E[i]+2)%5==E[body] for i in roles); dui=1 in roles; exc=body in (0,5); D=dui and not exc; Duse=use==1 and not exc
    return K,D,Duse,dui,exc
A=list(product(range(8),range(8),range(1,7)))
for R,expected in [(A,(384,110,25,141,108,36,99,2,45,22)),([r for r in A if (r[1]+1)%2==r[2]%2],(192,52,14,67,59,15,51,1,20,7))]:
    a=[row(*r) for r in R]
    actual=(len(a),sum(k and d for k,d,*_ in a),sum(d and not k for k,d,*_ in a),sum(k and not d for k,d,*_ in a),sum(not d and not k for k,d,*_ in a),sum(du for _,_,du,*_ in a),sum(d and not du for _,d,du,*_ in a),sum(du and not k for k,_,du,*_ in a),sum(dui and e for *_,dui,e in a),sum(k and dui and e for k,_,_,dui,e in a))
    assert actual==expected
print('PASS: 384/192 structure sets, D/K distinction, Duse, exception scope.')
