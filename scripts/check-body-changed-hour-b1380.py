"""Invert a date-method chart from the body, changed use and hour class."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import runpy
import json

lib=runpy.run_path(str(Path(__file__).with_name('check-inverse-changed-use-b1378.py')))
tri=lib['names']
dec=lib['decode']
bits=lib['triple']
number=lambda name: tri.index(name)+1
catalog=lib['catalog']
lookup={(number(z[0]),number(z[1]),n):(h,n)for (h,n),(z,t)in catalog.items()}

# Rows indexed by (body parity, changed use parity), then residue 0..3.
rule={(1,1):(1,None,5,None), (0,1):(1,6,4,None),
      (1,0):(5,None,2,3), (0,0):(4,6,2,3)}


def invert(b,c,h):
    i,j=number(b),number(c)
    n=rule[i%2,j%2][(h+i-j)%4]
    if n is None:
        return None
    after=list(bits[c]+bits[b] if n<=3 else bits[b]+bits[c])
    after[n-1]='10'[int(after[n-1])]
    return dec[''.join(after)],n


def record(k):
    z,b=catalog[k]
    return b,z[5 if k[1]<=3 else 4]


def generate():
    slots=defaultdict(set)
    for y,m,d,h in product(range(1,13),range(1,13),range(1,31),range(1,13)):
        q=y+m+d
        k=lookup[(q-1)%8+1,(q+h-1)%8+1,(q+h-1)%6+1]
        b,c=record(k)
        slots[b,c,h].add(k)
        assert invert(b,c,h)==k
    return slots


def check():
    slots=generate()
    assert len(slots)==288 and all(len(g)==1 for g in slots.values())
    compact=defaultdict(set)
    for (b,c,h),keys in slots.items():
        compact[b,c,h%4].update(keys)
    assert len(compact)==192 and all(len(g)==1 for g in compact.values())
    for b,c,r in product(tri,tri,range(4)):
        k=invert(b,c,r)
        assert compact.get((b,c,r),set())==({k} if k else set())
    ex={h:sorted(v) for (b,c,h),v in slots.items() if b==c=='震'}
    assert len({k for v in ex.values()for k in v})==4
    return dict(full=len(slots),compressed=len(compact),absent=256-len(compact),example=ex)


if __name__=='__main__':
    print(json.dumps(check(),ensure_ascii=False))
