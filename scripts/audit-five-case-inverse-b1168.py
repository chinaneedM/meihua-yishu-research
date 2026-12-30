"""Exhaustive, artificial comparison over bijections to 1..8, not historical rules."""
from itertools import permutations, combinations, product
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]
ORDER = '乾兑离震巽坎艮坤'
R = tuple(range(1,9))
REF = (R, 1)


def load(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json' % n)).read_text())['data']


def totals(model, cases):
    p,k = model
    return tuple(p[ORDER.index(r['upper'])]+p[ORDER.index(r['lower'])]+k*r['operands'][2] for r in cases)


def inverse():
    # Independent construction from the four different unordered sums modulo six.
    ans = set()
    for k in range(3):
        for qian,li,kan in permutations(R,3):
            choices = [[v for v in R if (v+known+hour*k-moving) % 6 == 0]
                       for known,hour,moving in [(qian,4,4),(li,7,5),(kan,7,3),(li,5,4)]]
            for xun,gen,kun,dui in product(*choices):
                remaining = set(R) - {qian,li,kan,xun,gen,kun,dui}
                if len(remaining) != 1:
                    continue
                ans.add(((qian,dui,li,remaining.pop(),xun,kan,gen,kun),k))
    return ans


def minimal(indices, rows, value, target_size):
    for size in range(len(indices)+1):
        hits = []
        for subset in combinations(indices,size):
            keep = [model for model in rows if all(value(model,i) == value(REF,i) for i in subset)]
            if len(keep) == target_size:
                hits.append(subset)
        if hits:
            return hits
    raise AssertionError('no distinguishing subset')


def analyze(cases):
    expected = tuple(r['total'] for r in cases)
    observed = tuple(r['moving']%6 for r in cases)
    candidates = {}
    for p in permutations(R):
        for k in range(3):
            model = p,k
            vals = totals(model,cases)
            if tuple(v%6 for v in vals) == observed:
                candidates[model] = vals
    assert set(candidates) == inverse()
    exact = [a for a,v in candidates.items() if v == expected]
    used = sorted({ORDER.index(row[field]) for row in cases for field in ('upper','lower')})
    def labels(rows):
        return [''.join(ORDER[i] for i in combo)
                for combo in minimal(used,rows,lambda m,i:m[0][i],1)]
    pairs = list(combinations(range(8),2))
    def values(i,j):
        return [p[i]+p[j] for p,k in exact]
    def unique(i,j):
        vals = [n%6 for n in values(i,j)]
        return vals.count((R[i]+R[j])%6) == 1
    return dict(
        order=ORDER, permutations=40320, tested=40320*3, multipliers=[0,1,2],
        by_lines=[sum(k==i for p,k in candidates) for i in range(3)],
        by_totals=[sum(k==i for p,k in exact) for i in range(3)],
        residue_maps=[len({tuple(t%6 for t in p) for p,k in candidates if k==i}) for i in range(3)],
        survivor_maps=[list(p) for p,k in exact],
        written_operands=''.join(ORDER[i] for i in used),
        minimal_labels_lines=labels(candidates),
        minimal_labels_totals=labels(exact),
        minimal_totals=[[cases[i]['page'] for i in sub] for sub in
                         minimal(range(5), candidates, lambda m,i:candidates[m][i],len(exact))],
        sum_discriminators=[ORDER[i]+ORDER[j] for i,j in pairs if len(set(values(i,j)))==4],
        line_discriminators_for_reference=[ORDER[i]+ORDER[j] for i,j in pairs if unique(i,j)],
        synthetic_kun_qian_wu=[[t+7,(t+6)%6+1] for t in values(0,7)],
        independent_construction=True)


def check(d):
    z = analyze(load(1167)['cases'])
    tests = dict(
        replay=d['computed'] == z,
        domain=z['tested'] == 120960 and z['written_operands'] == '乾兑离巽坎艮坤',
        line_filters=z['by_lines'] == [32,32,32] and z['residue_maps'] == [8,8,8],
        total_filters=z['by_totals'] == [0,4,0],
        swaps={tuple(v) for v in z['survivor_maps']} ==
            {(a,2,3,4,6-a,b,7,14-b) for a in (1,5) for b in (6,8)},
        label_minimality=z['minimal_labels_totals'] == ['乾坎','乾坤','巽坎','巽坤'] and
            z['minimal_labels_lines'] == ['乾兑坎','乾兑坤','乾离坤','乾艮坤','巽艮坤'],
        two_pages=z['minimal_totals'] == [[35,38]],
        controls=z['sum_discriminators'] == z['minimal_labels_totals'] and
            z['line_discriminators_for_reference'] == ['乾坤','巽坎'],
        example=z['synthetic_kun_qian_wu'] == [[16,4],[14,2],[20,2],[18,6]],
        no_images=d['page_count_by_source'] == {})
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__ == '__main__':
    rec = json.loads((ROOT/'docs/FIVE-CASE-INVERSE-B1168.json').read_text())
    assert check(rec['data']) == rec['review']['checks']
    print('B1168', len(rec['review']['checks']), 'PASS')
