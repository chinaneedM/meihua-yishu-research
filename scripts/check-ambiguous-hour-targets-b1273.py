"""Restrict to the original 14 targets on the date side. Compare sets, then positions."""
from pathlib import Path
import runpy
import json

ROOT = Path(__file__).resolve().parents[1]


def data(i):
    p, = (ROOT/'docs').glob(f'*-B{i}.json')
    return json.loads(p.read_bytes())['data']


def audit():
    m = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))
    lines = m['lines']()
    names = {x:h for h,x in lines.items()}
    ring = '木火土金水'
    corpus = runpy.run_path(str(ROOT / 'scripts/check-wealth-day-overlap-b1245.py'))
    maps = data(1240)['grid']
    profile = {}
    for name,j,b,slots,_,_,e in corpus['structures']():
        x = lines[name]
        changed = names[x[:j-1]+str(1-int(x[j-1]))+x[j:]]
        ix = ring.index(e[b])
        marked = [''.join(t for t in slots if e[t]==ring[ix-n]) for n in (1,2)]
        days = {key:[corpus['labels'](''.join(v['cells'][t][1] for t in tags))
                     for tags in marked] for key,v in maps.items()}
        profile[name,j] = dict(body=b,slots=''.join(slots),changed=changed,tags=marked,days=days)
    contrasts = []
    for name,j,lo,stage,count,_ in data(1270)['test']['rows']:
        if not count:
            continue
        u = m['TRI'].index(lines[name][3:])+1
        for h in range(1,13):
            if (u+h-lo)%8:
                continue
            A = [a for a in range(3,55) if (a-u)%8==0 and (a+h-j)%6==0]
            if not A:
                continue
            k = (u+lo+h-1)%6+1
            left,right = profile[name,j],profile[name,k]
            same = [key for key in maps if left['days'][key]==right['days'][key]]
            contrasts.append([name,h,A,j,k,left['body'],right['body'],left['tags'],right['tags'],
                              left['changed'],right['changed'],same])
    return contrasts


if __name__ == '__main__':
    rows = audit()
    assert rows == data(1273)['contrasts']
    print(len(rows), [a[:5] for a in rows if a[3]!=a[4] and a[-1]])
