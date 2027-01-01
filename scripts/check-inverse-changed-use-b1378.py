"""Inverse counts at a fixed body and changed use. Strings run from line 1 to line 6."""
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import runpy

lib=runpy.run_path(str(Path(__file__).with_name('check-matched-positions-b1331.py')))
names='乾兑离震巽坎艮坤'
triple=dict(zip(names,'111 110 101 100 011 010 001 000'.split()))
decode={bits:h for h,bits in lib['L'].items()}
catalog={(h,n):(z,t) for h,n,z,t,_ in lib['src']['catalog']()}


def invert(body,changed,lower):
    after=triple[changed]+triple[body] if lower else triple[body]+triple[changed]
    for n in ([1,2,3] if lower else [4,5,6]):
        bits=list(after)
        bits[n-1]='10'[int(bits[n-1])]
        k=decode[''.join(bits)],n
        z,t=catalog[k]
        assert t==body and z[5 if lower else 4]==changed
        yield k


def tables():
    number=lambda t:names.index(t)+1
    lookup={(number(z[0]),number(z[1]),n):(h,n)for (h,n),(z,t)in catalog.items()}
    date=set()
    separate=set()
    for y,m,d,r in product(range(1,13),range(1,13),range(1,31),range(1,13)):
        q=y+m+d
        date.add(lookup[(q-1)%8+1,(q+r-1)%8+1,(q+r-1)%6+1])
    for a,b,r in product(range(1,9),range(1,9),range(1,13)):
        separate.add(lookup[a,b,(a+b+r-1)%6+1])
    assert len(date)==192 and separate==set(catalog)
    rows=defaultdict(dict)
    for b,c in product(names,repeat=2):
        for lower in [True,False]:
            all_keys=list(invert(b,c,lower))
            selected=[k for k in all_keys if k in date]
            known=c if lower else b
            expected=([1] if number(known)%2 else [2,3]) if lower else ([5] if number(known)%2 else [4,6])
            assert [n for h,n in selected]==expected
            assert set(all_keys)<=separate and len(all_keys)==3
            rows[b+c]['lower' if lower else 'upper']=dict(date=selected,separate=all_keys)
    return dict(rows)


def check():
    rows=tables()
    counts=Counter(len(x['lower']['date'])+len(x['upper']['date'])for x in rows.values())
    assert counts=={2:16,3:32,4:16}
    assert rows['兑艮']['lower']['date']==[('革',1)]
    assert rows['震艮']['lower']['date']==[('丰',1)]
    return dict(no_side=dict(counts),examples={k:rows[k]for k in ['兑艮','震艮']})


if __name__=='__main__':
    print(json.dumps(check(),ensure_ascii=False))
