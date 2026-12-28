"""Test three conditional readings of 多 without choosing one as a rule."""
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
    d = load(1066)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    old = load(945)['continuous_readings_for_comparison']
    t = d['T']
    main_text = ''.join(t['columns'].values()).translate(str.maketrans(t['normalize']))
    check(main_text == old['ndl'] == old['kyushu'], 'N and Q')
    check(t['normalized']['equals_NQ'] and t['normalized']['length'] == len(main_text) == 97, 'positions')
    check('凡占行人' in old['keio'] and '〔為？〕乘旺' in old['keio'], 'Keio')
    notes = ''.join(r[2] for r in t['notes'])
    check('問イ来ル其ノ人' in notes and '出行ノ人' in notes and '待人ノ身ノ上' in notes, 'gloss')
    check('互卦變卦' in notes and '兌多' in notes and '兌有紛爭' in main_text, 'more')
    check('故ニ今以下ヲ省' in d['E'][0][2], 'omissions')
    check(any(x['id'] == 'V6' and '暂读' in x['korean'] for x in load(161)['variants']), 'V6')
    h = d['readings']['H']
    c = d['readings']['W']
    check('行人之盛旺' in h['small'] and '行人之盈旺' in c['7'], 'variants')
    check(all('之體' not in s for s in [h['small'], c['7']]), 'omit')
    check('為行人之體' in main_text and '行人即至' in main_text, 'body')
    check([len(h[str(i)]) for i in (1,2,3)] == [20,20,8], 'columns')
    check(''.join(h[str(i)] for i in (1,2,3)).replace('体','體').replace('克','尅') ==
          (c['5']+c['6']).replace('。',''), 'W and H')
    check(all(d['references'][k] is None for k in ('new_cast','exchange','delay_origin','exact_duration')), 'limits')
    p = d['probe']
    ids = p['indices']
    check(ids == [4,7,6,2] and p['target_order'] == list('震艮坎兑'), 'targets')
    check(p['threshold_fixed_by_text'] is None, 'threshold')
    layout = runpy.run_path(str(HERE/'audit-household-month-b962.py'))['layout']
    places = [[] for _ in range(3)]
    examples = {}
    for up,lo,line in product(range(1,9),range(1,9),range(1,7)):
        q = layout([up,lo],line)
        full = q['primary'] + q['inner'] + q['changed']
        lean = q['primary'] + q['inner'] + [q['changed'][1 if line <= 3 else 0]]
        sample = []
        for pile, slots in zip(places,[full,lean,full[2:]]):
            counts = Counter(slots)
            pile.append([counts[k] for k in ids])
            sample.append([k for k in ids if counts[k] >= 2])
        examples[(up,lo,line)] = dict(primary=[up,lo], moving=line, inner=q['inner'],
                                      changed=q['changed'], hits=sample)
    check(len(examples) == p['states'] == 384 and len(p['rows']) == 3, 'domain')
    for i,(rows,saved) in enumerate(zip(places,p['rows'])):
        width = 6-i
        check(saved['width'] == width, width)
        columns = list(zip(*rows))
        check(saved['maxima'] == list(map(max,columns)), width)
        check(saved['twice_or_more'] == [sum(n>=2 for n in col) for col in columns], width)
        check(saved['strict_majority'] == [sum(2*n>width for n in col) for col in columns] == [0]*4, width)
        multiple = Counter(sum(n>=2 for n in row) for row in rows)
        check(multiple[0] == saved['no_hit'] and multiple[1] == saved['single_hit'], width)
        check(sum(v for k,v in multiple.items() if k>=2) == saved['multi_hit'], width)
    for e in p['examples']:
        check(e == examples[(*e['primary'],e['moving'])], e)
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
