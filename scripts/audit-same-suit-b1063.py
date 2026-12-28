"""Check the printed figures and a hypothetical change of speaker independently."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'


def load(n):
    path, = DOCS.glob(f'*-B{n}.json')
    return json.loads(path.read_bytes())


def main():
    checks = 0

    def check(ok, label):
        nonlocal checks
        if not ok:
            raise ValueError(label)
        checks += 1

    d = load(1063)
    w = d['witnesses']
    for k, v in [('H', [24]), ('W', [73, 74])]:
        check({**w[k], 'viewed': v} == {**load(1062)['witnesses'][k], 'viewed': v}, k)
        check(w[k]['viewed'] == v, k)
    t = w['T']
    check(t['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], 'manifest')
    check(list(map(int, t['images'])) == [48, 49, 74, 75, 77, 207, 208], 'canvases')
    check(d['new_views'] == ['T'+n for n in t['images'] if n != '48'], 'new views')
    for n, r in t['images'].items():
        check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
        check(r['bytes'] > 0 and len(bytes.fromhex(r['sha256'])) == 32, n)
    check(len(d['via_B952']) == 4, 'collation')
    for x, y in zip(d['via_B952'], load(952)['witnesses']):
        c = [v for v in y['columns'] if v['kind'] == '官訟']
        s = ''.join(v['text'] for v in c)
        check([x['source'], x['start'], x['end']] == [y['id'], c[0]['at'], c[-1]['at']], x)
        check(x['loss'] in s and s.rstrip('。').endswith('官訟最'+x['end_phrase']), x)
        check(all(word in s for word in ('己勝人', '人勝己', '不止得理')), x)
    h = d['passages']['H24大1–5及小行']
    check('非為失禮' in h and '不止得理' in h, 'different graphs')
    note = ''.join(d['passages']['T49R1–3'])
    check(all(u in note for u in ('愚按', '同時', '同事', '同意ナラバ', '轉化')), 'conditional')
    sep = d['separation']
    check(sep['clocks'] is None and sep['swap'] is None, 'open')
    check(all(u in d['passages']['T207L1–6'] for u in sep['opponent_and_matter']), 'use')
    case = d['case']
    check(case['phrase'] == '今日動静如何' and case['tone_values'] == [1,4,3,3,1,1], 'tones')
    i = case['split']
    v = case['tone_values']
    check(i == 3 and case['hour_added'] is False, 'no hour')
    build = runpy.run_path(str(HERE/'audit-stroke-inputs-b992.py'))['build']
    check(case['casting'] == build(sum(v[:i]), sum(v[i:]), sum(v)), 'casting')
    layout = runpy.run_path(str(HERE/'audit-household-month-b962.py'))['layout']
    chart = layout([8,5], 1)
    figs = case['figure_top_down']
    check(figs == ['000111','000110','001011'], 'as seen from top')
    for label, bits in zip(('changed', 'primary', 'inner'), figs):
        check([8-int(bits[j:j+3][::-1],2) for j in (0,3)] == chart[label], label)
    check(case['figure_titles'][0] == '天地泰' and case['prose_changed'] == '地天泰', 'keep titles')
    exp = d['experiment']
    check(exp['domain'] == [8,8,6] and exp['order'] == '乾兑离震巽坎艮坤', 'domain')
    cycle = '木火土金水'
    labels = ['比和','体生用','体克用','用克体','用生体']
    coords = [cycle.index(z) for z in exp['elements']]
    check(exp['elements'] == '金金火木木水土土', 'elements')
    counts = Counter()
    incompatible = 0
    for upper, lower, line in product(range(1,9), range(1,9), range(1,7)):
        p = layout([upper,lower], line)
        a,b = p['body'],p['use']
        if (a,b) != ((upper, lower) if line <= 3 else (lower, upper)):
            raise ValueError(p)
        rel = labels[(coords[b-1]-coords[a-1]) % 5]
        counts[rel] += 1
        if rel not in ('体克用','用克体'):
            continue
        winners = [side[rel == '用克体'] for side in ('甲乙','乙甲')]
        incompatible += int(len(set(winners)) > 1)
        if winners != exp['reassign_winner'][rel] or winners[:1]*2 != exp['hold_first_reference'][rel]:
            raise ValueError(rel)
    check(counts == exp['counts'] and sum(counts.values()) == 384, 'partition')
    check(incompatible == exp['incompatible'] == 156, 'incompatible')
    check(exp['unclassified'] == 384 - incompatible == 228, 'do not force a winner')
    z = exp['counterfactual']
    check([z['body'],z['use']] == [exp['order'][chart[k]-1] for k in ('body','use')], 'roles')
    check(z['relation'] == '用克体' and z['same_plate_twice'] == exp['reassign_winner'][z['relation']], 'example')
    print('B1063 PASS', checks, 'checks across 384 structures', dict(counts))


if __name__ == '__main__':
    main()
