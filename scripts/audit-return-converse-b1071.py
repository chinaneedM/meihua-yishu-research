"""Collate return clauses and test a possible single omission, not its history."""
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
    d = load(1071)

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
    r = d['reading']
    for k, row in r['loci'].items():
        check(len(row) == len(r['units']) == 8, k)
    for k in ('m','W','X'):
        check(r['key'][k] == [['应','世','即归'],['世','应','不归']], k)
    check(r['key']['S'] == [['应','世','不归不来']], 'explicit moving clause')
    c = load(1070)['S']['context']
    check(r['S'] == [c[t] for t in ('S86L1','S86L4','S86L5')], 'S')
    check('世爻を剋' in r['S'][0] and '歸らず、又來らず' in r['S'][0], 'negative pair')
    x = d['loss_test']
    s, end = x['source'], x['repeated']
    check(r['m'][4] == s and s.count(end) == 2, 'repeated ending')
    a, b = s.index(end)+len(end), s.rindex(end)+len(end)
    check(s[a:b] == x['skip'], 'span')
    check(s[:a]+s[b:] == x['simulated'] == '應爻動テ世爻ヲ尅スレバ歸ラズ', 'simulation')
    hits = [(i,j) for i in range(len(s)) for j in range(i+1,len(s)+1)
            if s[:i]+s[j:] == x['simulated']]
    check(hits == [(a-i,b-i) for i in reversed(range(len(end)+1))], 'same splice')
    check(len(hits) == 7 and b-a == 13, 'character offsets')
    check(not any(s[:i]+s[j:] == r['S'][0] for i,j in hits), 'not literal')
    check(x['S_verbatim'] is False and x['mechanism'] is None, 'uncertain')
    t = d['days']
    prior = load(1069)['time_table']
    check(''.join(row['element'] for row in prior) == t['S_order'] == '水火木金土', 'S order')
    original = {row['element']:[row['stem_days'],row['branch_days']] for row in prior}
    for k in ('m','W','X'):
        check(''.join(z[0] for z in t[k]) == '金水木火土', k)
        for e,u,vv in t[k]:
            check([u,vv] == original[e], (k,e))
    check(t['priority'] is t['first_day'] is None, 'no epoch')
    check(d['new_views'] == ['m113','W104','X17'], 'coverage')
    check(d['ledger']['new_cases'] == d['ledger']['new_independent_textual_lineages'] == 0, 'limits')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
