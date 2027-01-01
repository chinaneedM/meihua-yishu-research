"""B1245: compare branch labels for two relations, with no empirical outcome assumptions."""
from pathlib import Path
import json
import runpy
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RING = '子丑寅卯辰巳午未申酉戌亥'


def data(i):
    p, = (ROOT / 'docs').glob(f'*-B{i}.json')
    return json.loads(p.read_bytes())


def labels(vals):
    return ''.join(x for x in RING if x in vals)


def structures():
    source = runpy.run_path(str(ROOT/'scripts/audit-month-body-b973.py'))
    codes = source['lines']()
    tri = dict(zip(source['TRI'], '乾兌離震巽坎艮坤', strict=True))
    element = dict(zip('乾兌離震巽坎艮坤', '金金火木木水土土', strict=True))
    parent = dict(zip('木火土金水', '水木火土金'))
    controlled = dict(zip('木火土金水', '土金水木火'))
    for name, bits in codes.items():
        if name in ('乾', '坤'):
            continue
        for i in range(6):
            side = 0 if i < 3 else 3
            changed = bits[:i] + str(1-int(bits[i])) + bits[i+1:]
            body = tri[bits[3-side:6-side]]
            roles = [tri[s] for s in [bits[side:side+3], bits[1:4], bits[2:5], changed[side:side+3]]]
            supports = [x for x in roles if element[x] == parent[element[body]]]
            targets = [x for x in roles if element[x] == controlled[element[body]]]
            yield name, i+1, body, roles, supports, targets, element


def compare():
    counter = Counter()
    grid = data(1240)['data']['grid']
    proxy = data(155)['branchProxy']
    overlaps = []
    for name, line, body, roles, left, right, element in structures():
        counter['all'] += 1
        if left:
            counter['base'] += 1
        if not (left and right):
            continue
        counter['joint'] += 1
        for k in ('element','w','n'):
            def seen(side):
                return set().union(*(set(proxy[element[g]] if k == 'element'
                                         else grid[k]['cells'][g][1]) for g in side))
            x, y = seen(left), seen(right)
            counter[k+('_shared' if x & y else '_apart')] += 1
            if x & y:
                overlaps.append([name,line,body,''.join(roles),k,labels(x),labels(y),labels(x & y)])
    b = data(155)['counts']
    assert (counter['all'],counter['base'],counter['joint']) == (b['total'],b['baseGain'],b['andGain'])
    return dict(counts=dict(counter),shared_rows=overlaps)


if __name__ == '__main__':
    r = compare()
    assert r == data(1245)['data']['comparison']
    print(r['counts'])
