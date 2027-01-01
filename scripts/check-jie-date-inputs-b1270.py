"""Apply the B1194 input restriction to B1267-69, keeping multiplicity separate."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]


def audit():
    m = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))
    lookup = {x:h for h,x in m['lines']().items()}
    tri = m['TRI']
    weights = Counter()
    samples = {}
    for y, mo, d, hr in product(range(1,13),range(1,13),range(1,31),range(1,13)):
        a = y+mo+d
        t = a+hr
        key = (lookup[tri[(t-1)%8]+tri[(a-1)%8]], (t-1)%6+1)
        weights[key] += 1
        samples.setdefault(key, [y,mo,d,hr])
    assert sum(weights.values()) == 51840 and len(weights) == 192
    for x,h in lookup.items():
        for i in range(1,7):
            assert ((h,i) in weights) == ((tri.index(x[:3])+1)%2==i%2)
    structures = runpy.run_path(str(ROOT/'scripts/check-wealth-day-overlap-b1245.py'))['structures']
    ring = '木火土金水'
    four = Counter()
    empty = Counter()
    stages = Counter()
    rows = []
    for name,j,b,g,s,_,e in structures():
        body = ring.index(e[b])
        k = any(e[t] == ring[body-2] for t in g)
        flag = '有生' if s else '无生'
        flag += '有克' if k else '无克'
        key = name,j
        if weights[key]:
            four[flag] += 1
            if not s and not k:
                empty['同泄制克生'[(ring.index(e[g[0]])-body)%5]] += 1
        if e[g[0]] != ring[(body+1)%5] or k:
            continue
        source = '互' if any(e[t] == ring[body-1] for t in g[1:3]) else ''
        source += '变' if e[g[3]] == ring[body-1] else ''
        source = source or '无'
        if weights[key]:
            stages[source] += 1
        rows.append([name,j,tri.index(m['lines']()[name][:3])+1,source,weights[key],samples.get(key)])
    assert len(rows)==14 and sum(four.values())==186
    return dict(four=dict(four), empty=dict(empty), stages=dict(stages), rows=rows,
                jie=[[j,weights['解',j],samples.get(('解',j))] for j in [4,5,6]])


if __name__ == '__main__':
    p, = (ROOT/'docs').glob('*-B1270.json')
    result = audit()
    assert result == json.loads(p.read_bytes())['data']['test']
    print(result['four'], result['empty'], result['stages'], result['jie'])
