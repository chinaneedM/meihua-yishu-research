"""Adjacent label transitions, without asserting a historical calendar."""
from collections import Counter
from itertools import product


def chart(y,m,d,h):
    q=y+m+d
    return (q-1)%8+1,(q+h-1)%8+1,(q+h-1)%6+1


def check():
    rows = {}
    for group,months in [('ordinary',12),('ordinal_control',13)]:
        counts=Counter()
        steps={}
        for y,m in product(range(1,13),range(1,months+1)):
            edges=[('within',(y,m,d),(y,m,d+1)) for d in range(1,30)]
            for d in [29,30]:
                if m<months:
                    edges.append(('next',(y,m,d),(y,m+1,1)))
                else:
                    edges.append(('year',(y,m,d),(y%12+1,1,1)))
                if group=='ordinary':
                    edges.append(('repeat',(y,m,d),(y,m,1)))
            for tag,a,b in edges:
                delta=sum(b)-sum(a)
                key=tag+'_'+str(delta)
                if key not in steps:
                    full=[]
                    same=[]
                    roles=[]
                    for h,j in product(range(1,13),repeat=2):
                        p,q=chart(*a,h),chart(*b,j)
                        if p[:2]==q[:2]:
                            same.append([h,j])
                            if (p[2]<=3)==(q[2]<=3):
                                roles.append([h,j])
                            if p==q:
                                full.append([h,j])
                        assert (p[:2]==q[:2])==(delta%8==0 and (delta+j-h)%8==0)
                        assert (p==q)==(delta%8==0 and (delta+j-h)%24==0)
                    steps[key]=dict(example=[a,b],same=same,roles=roles,full=full)
                assert (chart(*a,1)[0]==chart(*b,1)[0])==(delta%8==0)
                counts[key]+=1
        rows[group]=dict(steps=steps,counts=dict(counts))
    assert not any(v['same'] for v in rows['ordinary']['steps'].values())
    hit={k:v for k,v in rows['ordinal_control']['steps'].items() if v['same']}
    assert list(hit)==['year_-40']
    assert hit['year_-40']['full']==[[h,h-8]for h in range(9,13)]
    return rows


if __name__=='__main__':
    for group,data in check().items():
        print(group, {k:[len(v[i]) for i in ('same','roles','full')]for k,v in data['steps'].items() if v['same']})
