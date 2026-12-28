"""Verify two distinct prompts, stop points, and inverse hour identifiability."""
from collections import defaultdict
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
    d = load(1073)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k in ('D','S'):
            if k == 'S' and int(d['batch'][1:]) >= 1069:
                check(x['manifest_sha256'] == load(1068)['witnesses']['S']['manifest_sha256'], 'S')
                for n,r in x['images'].items():
                    check(r['canvas'].endswith('/'+n) and f'/R{int(n):07d}/' in r['url'], n)
                    check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
                continue
            prev = load(984 if k == 'D' else 986)['witnesses'][k.lower()]
            check(x['manifest_sha256'] == prev['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r == prev['images'][n], (k,n))
        elif k == 'm':
            check(x['manifest_sha256'] == load(991)['witnesses']['m']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'THKK-22644-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0 and min(r['wh']) > 0, n)
        elif 'pdf_identity_from' in x:
            y = load(int(x['pdf_identity_from'][1:]))['witnesses'][k]
            check(all(x[j] == y[j] for j in ('source','url','sha256','bytes','pages')), k)
            check(list(map(int,x['images'])) == x['viewed'], k)
            for n,r in x['images'].items():
                check(f"/page{n}-{r['wh'][0]}px-" in r['url'] and int(n) <= x['pages'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif 'file_url' in x and 'images' in x:
            for n,r in x['images'].items():
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'H1':
            f = load(964)['originals'][0]
            check([x[j] for j in ('source','url','sha256','bytes','pages')] ==
                  [f[j] for j in ('source','file_url','sha256','bytes','pdf_pages')], k)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'] + d['ledger']['new_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    for n,b in ((55,1008),(56,1008),(176,993)):
        check(w['m']['images'][str(n)]['sha256'] == load(b)['witnesses']['m']['images'][str(n)]['sha256'], n)
    for k,p in [('m',[55,56,176]),('W',[52,53,164]),('X',[69]),('H',[50,51]),('F',[49,50]),('G',[49,50])]:
        check(list(map(int,w[k]['images'])) == p, k)
    ts = d['travel']['loci']
    vs = d['visitor']['loci']
    check('タトヘバ出行ヲ占ニ' in ts['m55L10=W52L10'], 'travel')
    check('申ノ時九ツ加テ' in ts['m55L12=W52L12'], 'input')
    check('地天泰' in ts['m56R2=W53R2'] and '動爻' not in ''.join(ts.values()), 'stop')
    for text in (''.join(z for k,z in vs.items() if k.startswith('m')),
                 ''.join(z for k,z in vs.items() if k.startswith('X'))):
        check('午ノ時ニ人來テ一代ノ善惡ノ占ヲ頼時' in text, 'role')
        check('午ノ時七數加テ三十一數' in text, 'addition')
        check('此爻ニ生ルヽ人ハ' in text and text.index('初動爻') < text.index('此爻ニ生'), 'birth')
    for k in ['F','G']:
        check('假如ハ' in next(txt for loc,txt in d['parallel'].items() if k+'49R' in loc), k)
    v0,t0 = (d['roles'][k] for k in ('visitor','travel'))
    check(v0['birth_inputs'] is v0['querent_is_subject'] is None, 'birth unknown')
    check(t0['departure'] is t0['actual_query'] is None, 'departure unknown')

    def cast(a,h):
        return (a-1)%8+1,(a+h-1)%8+1,(a+h-1)%6+1

    for z in (v0,t0):
        a,h = sum(z['numbers'][:3]),z['numbers'][-1]
        check(a == z['sum'] and a+h == z['total'], a)
        check(list(cast(a,h)[:2]) == z['chart'][:2], h)
    y = load(1008)['calculation']['examples'][1]
    check(t0['numbers'] == y['ordinary']['inputs'] and y['printed_move'] is False, 'travel prior')
    check(t0['chart'][2] is None and t0['computed_move'] == y['ordinary']['move'] == cast(16,9)[2], 'modern')
    prior = load(993)['calculation']['date']['printed']
    check(v0['chart'] == [prior[k] for k in ('upper','lower','move')] == list(cast(24,7)), 'printed')
    inv = d['inverse']
    for k,z in d['roles'].items():
        known = inv['known_A'][k]
        a = z['sum']
        hours = [h for h in range(1,13) if cast(a,h)[:2] == tuple(z['chart'][:2])]
        check(hours == known['hex'], k)
        check([h for h in hours if cast(a,h)[2] == 1] == known['if_first_line' if k=='travel' else 'with_line'], k)
    slots = defaultdict(list)
    for a,h in product(range(1,25),range(1,13)):
        slots[cast(a,h)].append([a,h])
    tab = inv['unknown_A']
    check(len(slots) == tab['distinct'] == 192, 'reachable')
    check(all((l-j)%2 == 0 for u,l,j in slots), 'parity')
    groups = [sorted(h for a,h in vals) for vals in slots.values()]
    check(sum(len(g)==1 for g in groups) == tab['unique_hour'] == 96, 'one')
    check(sum(len(g)==2 for g in groups) == tab['two_hours'] == 96, 'two')
    check(sorted({g[0] for g in groups if len(g)==1}) == tab['unpaired'], 'singletons')
    check(sorted({tuple(g) for g in groups if len(g)==2}) == list(map(tuple,tab['pairs'])), 'pairs')
    check(slots[(8,1,1)] == tab['tai_line_1'] and slots[(8,7,1)] == tab['qian_line_1'], 'inverses')
    check(cast(1+5+18,1) == cast(1+5+10,9) == (8,1,1), 'counterexample')
    check(not d['new_views'] and not d['ledger']['new_cases'], 'scope')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
