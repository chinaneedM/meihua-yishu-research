"""B1293. Cast, change, form mutual trigrams, and score using the same trial table."""
from itertools import permutations
from pathlib import Path
from runpy import run_path
import json

ROOT = Path(__file__).resolve().parents[1]
# Enumerate the eight line shapes. Here the order names the shapes, not the assigned numbers.
ORDER = '乾兑离震巽坎艮坤'
SHAPE = {t:format(7-i,'03b') for i,t in enumerate(ORDER)}
T = {w:t for t,w in SHAPE.items()}
OBS = ('坎巽离兑坤巽','震离兑巽震震','巽震艮坤巽兑')


def ordinary(word,n):
    y = word[:n-1]+str(1-int(word[n-1]))+word[n:]
    return ''.join(T[w] for w in (word[3:],word[:3],word[2:5],word[1:4],y[3:],y[:3]))


def compute():
    tests = ('total','changed','mutual','body','pair','full','changed_total',
             'changed_mutual','changed_mutual_body','full_total','body_total','mutual_total')
    out = {}
    for k in [21,31]:
        ix = [((16+j-1)%8,(23+j-1)%8,(23+j-1)%6+1) for j in (6,4,k)]
        bucket = {str(y): dict(counts=dict.fromkeys(tests,0),examples={}) for y in [22,27]}
        for perm in permutations(ORDER):
            table = {t:i+1 for i,t in enumerate(perm)}
            slots = [ordinary(SHAPE[perm[l]]+SHAPE[perm[u]],n) for u,l,n in ix]
            totals = [sum(table[t] for t in row) for row in slots]
            changed = all(z[4:]==b[4:] for z,b in zip(slots,OBS))
            mutual = all(z[2:4]==b[2:4] for z,b in zip(slots,OBS))
            body = all(z[int(n>3)]==c for z,(_,_,n),c in zip(slots,ix,'巽震巽'))
            pair = all(z[:2]==b[:2] for z,b in zip(slots,OBS))
            full = tuple(slots)==OBS
            assert full == (pair and changed)
            for y in [22,27]:
                total = totals==[29,y,31]
                flags = (total,changed,mutual,body,pair,full,changed and total,
                         changed and mutual,changed and mutual and body,
                         full and total,body and total,mutual and total)
                box = bucket[str(y)]
                for test,ok in zip(tests,flags):
                    if ok:
                        box['counts'][test]+=1
                        if test in ('total','full','changed_total','full_total'):
                            eg = box['examples'].setdefault(test,[])
                            if len(eg)<24:
                                eg.append(''.join(str(table[t]) for t in ORDER))
        out[str(k)] = dict(inputs=[[u+1,l+1,n] for u,l,n in ix],years=bucket)
    return out


if __name__ == '__main__':
    d = compute()
    f = ROOT/'docs/RECAST-THREE-HOUSES-B1293.json'
    if f.exists():
        assert json.loads(f.read_text(encoding='utf8'))['data']['recast'] == d
    for k,v in d.items():
        for y,r in v['years'].items():
            print(k,y,r['counts'],r['examples'].get('full_total'))
