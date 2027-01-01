"""B1269. Keep the base hexagram, moving half and original nuclear pair fixed."""
import json
from pathlib import Path
import runpy
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]


def audit():
    m = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))
    names = {x: n for n, x in m['lines']().items()}
    tri = dict(zip(m['TRI'], '乾兑离震巽坎艮坤'))
    elt = dict(zip('乾兑离震巽坎艮坤', '金金火木木水土土'))
    ring = '木火土金水'
    groups = defaultdict(list)
    classes = Counter()
    for x, name in names.items():
        if name in ('乾', '坤'):
            continue
        for i in range(6):
            lo = 0 if i < 3 else 3
            body = tri[x[3-lo:6-lo]]
            use = tri[x[lo:lo+3]]
            ix = ring.index(elt[body])
            generate = ring[(ix-1) % 5]
            control = ring[(ix-2) % 5]
            if elt[use] != ring[(ix+1) % 5]:
                continue
            y = x[:i] + str(1-int(x[i])) + x[i+1:]
            old = tri[x[1:4]] + tri[x[2:5]]
            new = tri[y[1:4]] + tri[y[2:5]]
            changed = tri[y[lo:lo+3]]
            def key(slots):
                values = {elt[t] for t in slots}
                return ('生' if generate in values else '') + ('克' if control in values else '') or '无'
            k = key(use+old+changed)
            if '克' not in k:
                stage = ('互' if generate in map(elt.get, old) else '')
                stage += '变' if elt[changed] == generate else ''
                classes[stage or '无'] += 1
            groups[name].append([i+1, body, use, old, names[y], changed, new, k,
                                 key(use+new+changed), key(use+old+changed+new)])
    assert len(groups) == 24 and all(len(v) == 3 for v in groups.values())
    selected = {n: rows for n, rows in groups.items() if any('克' not in r[7] for r in rows)}
    assert classes == {'互':9, '互变':3, '变':1, '无':1}
    assert [n for n, rows in groups.items() if {r[7] for r in rows} == {'生','克','无'}] == ['解']
    assert [r[7:] for r in selected['解']] == [[k]*3 for k in ['克','生','无']]
    return dict(counts=dict(classes), rows=selected)


if __name__ == '__main__':
    p, = (ROOT / 'docs').glob('*-B1269.json')
    result = audit()
    assert result == json.loads(p.read_bytes())['data']['test']
    print(result['counts'], result['rows']['解'])
