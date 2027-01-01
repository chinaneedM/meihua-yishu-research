"""Exhaustive one-to-one reassignment of the eight resulting captions, not whole stories."""
from itertools import permutations
from pathlib import Path
import json
import runpy

ROOT = Path(__file__).resolve().parents[1]
ALL = tuple(range(8))
# W first use inferred from prose, W sixth from the disputed figure.
USE = '下下下上上上下下'


def analyze():
    r, = (ROOT / 'docs').glob('*-B140.json')
    original = json.loads(r.read_bytes())['formal']['rows']
    base = [a['figureTopDown'][::-1] for a in original]
    table = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))['lines']()
    titles = ['咸', '临', '乾', '噬嗑', '睽', '兑', '咸', '兑']
    out = {}
    for mode in ['full', 'either', 'role', 'role_relax_6', 'role_and_4th_in_5']:
        options = []
        for k, x in enumerate(base):
            row = [[] for _ in ALL]
            for i in range(6):
                side = '下' if i < 3 else '上'
                if mode.startswith('role') and USE[k] != side:
                    if not (mode == 'role_relax_6' and k == 5):
                        continue
                if mode == 'role_and_4th_in_5' and k == 4 and i != 3:
                    continue
                y = x[:i]+str(1-int(x[i]))+x[i+1:]
                changed = y[:3] if i < 3 else y[3:]
                for j, title in enumerate(titles):
                    ok = table[title] == y
                    if mode != 'full' and title in '乾兑':
                        ok |= changed == table[title][:3]
                    if ok:
                        row[j].append(i+1)
            options.append(row)
        best = count = 0
        exact = sum(bool(row[i]) for i, row in enumerate(options))
        impossible = [i+1 for i, row in enumerate(options) if not any(row)]
        empty = [j+1 for j in ALL if not any(row[j] for row in options)]
        for order in permutations(ALL):
            score = sum(bool(options[i][j]) for i,j in enumerate(order))
            if score > best:
                count, best = 0, score
            count += int(score == best)
        out[mode] = dict(original=exact, best=best, orders=count, no_result=impossible,
                         no_origin=empty, possible={i+1:{j+1:cell for j,cell in enumerate(row)
                                                       if cell} for i,row in enumerate(options)})
    return out


if __name__ == '__main__':
    out = analyze()
    audit, = (ROOT / 'docs').glob('*-B1262.json')
    assert json.loads(json.dumps(out)) == json.loads(audit.read_bytes())['data']['cases']
    print({k: v['best'] for k, v in out.items()})
