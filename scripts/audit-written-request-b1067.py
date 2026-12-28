"""Match the two written-request passages and isolate a character-count control."""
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
    d = load(1067)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'H1':
            f = load(964)['originals'][0]
            check([x[j] for j in ('source','url','sha256','bytes','pages')] ==
                  [f[j] for j in ('source','file_url','sha256','bytes','pdf_pages')], k)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    check(w['H1']['viewed'] == [37,38,39], 'first file')
    note, = [r for r in load(933)['teaching_notes'] if r['id'] == 'SND-N02']
    check(note['witness_pages'] == d['earlier_page_indices'], 'previous indices')
    for k in ['H1','W']:
        check([n+1 for n in note['witness_pages'][w[k]['source']]] == w[k]['viewed'][:2], k)
    cols = d['columns']
    check(len(cols) == 39, 'column count')
    check('書寫來章' in cols['W19R5'] and '書寫來意' in cols['H38R1'], 'head')
    check(cols['W20R3'].replace('。','') == cols['H38R11'].strip('○'), 'subitem')
    check('合末後聞一語' in cols['H38R3'] and '或末後所聞一句' in cols['W19R7'], 'connective')
    check('合尺寸' in cols['H37R9'] and '或寫' in cols['H38R11'], 'same page controls')
    check(''.join(cols['H38R'+str(i)] for i in (4,5,6)).count('取諸其身者如頭動為乾') == 2, 'repeat')
    for k in ['W20R1','H38R9']:
        check('觸其外物' in cols[k] and '起卦之時' in cols[k], k)
    for k in ['W20R2','H38R10']:
        check('望梅' in cols[k], k)
    for k in ['W20R5','H39R2']:
        check('三例' in cols[k], k)
    t,e = [d['japanese'][k] for k in ('T','E')]
    check('觀梅' in t[3][2] and '觀梅' in e[2][2], 'other branch')
    check('其字數' in t[4][2] and '玉章' in t[5][2] and '書札' in t[5][2], 'T')
    check(all(r in e[3][2] for r in ['書札','口上書','書面ノ字數','字畫']), 'E')
    check(all(vv is None for vv in d['not_fixed'].values()), 'unfilled')
    p = d['test']
    case = load(1063)['case']
    check(''.join(p['partition']) == case['phrase'] == p['anchor'], 'phrase')
    for s in (d['links_back']['T44R–L'],t[5][2],d['links_back']['E40R6–L5']):
        check(p['anchor'] in s, 'cross reference')
    check('十一字以上' in d['links_back']['T46L'], 'length boundary')
    check(p['tone_cast'] == case['casting'] and p['hour_selected_by_text'] is None, 'printed example')
    values = case['tone_values']
    x,y = map(len,p['partition'])
    check((x,y,sum(values[:x]),sum(values[x:])) == (3,3,8,5), 'tone sums')
    layout = runpy.run_path(str(HERE/'audit-household-month-b962.py'))['layout']
    check(layout([x,y],x+y)['changed'] == [4,3], 'count-only outcome')
    check(p['pure_count_control'] == dict(upper=3, lower=3, total=6, move=6,
          original='离', nuclear='大过', result='丰'), 'count only')
    check(p['hours'] == [1,12], 'control range')
    for k,up,lo,line_only in [('pure_count_plus_line_hour_same_chart',3,3,True),
                              ('tone_plus_line_hour_same_chart',8,5,True),
                              ('tone_plus_both_lower_and_line_same_chart',8,5,False)]:
        hits = []
        for h in range(1,13):
            lower = (lo+(0 if line_only else h))%8 or 8
            moving = (up+lo+h)%6 or 6
            if [up,lower,moving] == [8,5,1]:
                hits.append(h)
        check(hits == p[k], k)
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
