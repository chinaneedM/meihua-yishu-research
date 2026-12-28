"""Keep the 1714 comparison separate from both the older print and casting rules."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def load(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    d = load('BUNRUI-AND-THE-INSERT-B1061.json')
    earlier = load('ENGISHIKI-AND-HOUR-NAMES-B1059.json')
    reg = {s['id']:s for s in load('SOURCE-REGISTRY-R1.json')['sources']}
    w = d['witness']
    checks = 0

    def check(ok, name):
        nonlocal checks
        if not ok:
            raise ValueError(name)
        checks += 1

    check(w['manifest_sha256'].startswith('a667d424bb7cb7') and w['canvases']==221, 'manifest')
    check(w['source'] == 'MH-S-2675', 'registry')
    check(w['metadata']['DOI'] == reg[w['source']]['doi'] == '10.20730/100108009', 'item')
    check(w['metadata']['Date'] == '正徳４', 'date')
    check(w['attribution'] == reg[w['source']]['attribution'] and '金沢' in w['attribution'], 'credit')
    check(w['license'] == reg[w['source']]['license'], 'rights')
    for i in [2670,2672]:
        check(reg[f'MH-S-{i}']['recheck_B1061']['audit'].endswith('B1061.json'), i)
    check(d['insert'] == earlier['files']['insert'], 'same insert')
    for n,h in [(7,'47dcc53d81bb'),(8,'31b488b5c182'),(28,'909d0a79e2b9'),(29,'3a8d78a6b0ba')]:
        im = w['images'][str(n)]
        check(im['canvas'].endswith('/canvas/'+str(n-1)), n)
        check(f'-{n-1:05d}.tif' in im['url'], n)
        check(im['sha256'].startswith(h), n)
    check(w['images']['29']['wh'] == [7280,5168], 'original size')
    check([v['insert'] for v in d['variants']] == ['〔五？〕','五四'], 'do not normalize')
    check([v['print'] for v in d['variants']] == ['九','五四'], 'base text')
    data = d['data']
    check(data['positive']+data['negative'] == '子丑寅卯辰巳午未申酉戌亥', 'columns')
    check(data['time_labels'] == earlier['layers'][3]['digits'], 'insert agrees with diagram')
    check(len(d['comparison']) == 6, 'positions')
    for i,(v,n) in enumerate(zip(d['comparison'],data['time_labels']),1):
        check(data['printed_factors'][i-1] == '一二三四五六'[i-1]+'九', i)
        check(v['i'] == i and v['product'] == i*9, i)
        check(v['last_digit'] == int(str(v['product'])[-1]) == n, i)
        check(v['complement'] == 10-i == n and v['pair_total'] == i+n == 10, i)
        for j in [i-1, i+5]:
            row = earlier['rows'][j]
            check(row['product'] == v['product'] and row['drum'] == n, j)
    c = d['conclusions']
    check(c['digit_sum'] == sum(data['time_labels']) == 39, 'label sum')
    check(c['position_sum'] == sum(range(1,7)) == 21, 'index sum')
    check(c['pair_sum'] == c['position_sum'] + c['digit_sum'] == 60, 'pairs')
    check(c['last_product'] == d['comparison'][-1]['product'] == 54, 'do not replace 54 by 60')
    check(c['added_independent_proofs'] == 0 and data['explicit_cast'] is None, 'limits')
    check(d['ledger']['new_page_coverage'] == len(w['images']) == 4, 'views')
    check(d['ledger']['new_rules'] == d['ledger']['new_predictive_validation'] == 0, 'scope')
    print(f'B1061 PASS {checks} checks / 4 views / 6 pairs')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
