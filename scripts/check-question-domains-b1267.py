"""Structural contrasts only. Rows are not observations of events."""
import json
from pathlib import Path
import runpy
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]


def analyze():
    case = runpy.run_path(str(ROOT / 'scripts/check-wealth-day-overlap-b1245.py'))
    ring = '木火土金水'
    codes = '同泄制克生'
    count = Counter()
    first = defaultdict(Counter)
    neither = []
    for name, line, body, slots, support, targets, e in case['structures']():
        relation = ''.join(codes[(ring.index(e[t])-ring.index(e[body])) % 5] for t in slots)
        assert ('生' in relation) == bool(support)
        assert ('制' in relation) == bool(targets)
        key = ('有生' if support else '无生') + ('有克' if '克' in relation else '无克')
        count[key] += 1
        first[key][relation[0]] += 1
        if key == '无生无克':
            neither.append([name, line, body, ''.join(slots), relation])
    assert sum(count.values()) == 372
    assert first['无生无克'] == {'同':11, '制':18, '泄':1}
    assert [r for r in neither if r[4][0]=='泄'] == [['解',6,'坎','震離坎離','泄制同制']]
    return dict(counts=dict(count), original={k:dict(v) for k,v in first.items()}, neither=neither)


if __name__ == '__main__':
    p, = (ROOT / 'docs').glob('*-B1267.json')
    result = analyze()
    assert result == json.loads(p.read_bytes())['data']['test']
    print(result['counts'], result['original']['无生无克'])
