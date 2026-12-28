"""Separate the reported outing from conditional solutions for the consultation date."""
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
    d = load(1068)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k in ('D','S'):
            prev = load(984 if k == 'D' else 986)['witnesses'][k.lower()]
            check(x['manifest_sha256'] == prev['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r == prev['images'][n], (k,n))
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
    e = d['episode']
    r = e['rows']
    check(e['case_count'] == 1 and '釋白純' in r['65L4'], 'one narrative')
    check('服部某' in r['65L5'] and '五月五日。加茂' in r['65L6'], 'outing')
    check('時刻過' in r['65L6']+r['65L7'] and '因テ問筮' in r['65L7'], 'delay')
    check('巽為風ノ五爻變' in r['65L7'], 'chart')
    prediction,after = (r['65L8']+r['65L9']).split('彼生')
    check('夜' not in prediction and '夜ニ入テ還來' in after, 'not a forecast time')
    check('予其狀ヲ云テ' in r['65L9']+r['66R1'] and '生答ヘン言ナク' in r['66R1'], 'speaker')
    check('一封' in r['66R4–7'] and '一封' not in ''.join(r[k] for k in list(r)[1:-1]), 'boundary')
    check(all(y is None for y in e['missing'].values()), 'unknowns')
    c = d['manual']['columns']
    for side,count in zip(('85R','85L','86R','86L','87R','87L'), (10,12,12,11,11,9)):
        check([int(k[4:]) for k in c if k.startswith('S'+side)] == list(range(1,count+1)), side)
    check(len(c) == 65 and '待人' in c['S85R4'] and '待人には二樣' in c['S85R5'], 'two roles')
    check('用を待人' in c['S85R9'] and '用卦を消息' in c['S87R3'], 'change of targets')
    check('天玄賦' in c['S86R6'] and '歸期' in c['S86L6'] and '來期' in c['S86L6'], 'layers')
    check('途中' in c['S87R11'] and '着手' in c['S87L3'] and '失踪者' in c['S87L9'], 'messages')
    check(d['manual']['assignment_to_prior_case'] is None, 'no invented transfer')
    m = d['model']
    chart = runpy.run_path(str(HERE/'audit-horeki-dates-b984.py'))['chart']
    check(m['range_inclusive'] == [[1,12],[1,12],[1,30],[1,12]], 'arithmetic domain')
    solutions = []
    for y,mo,day,hour in product(*(range(a,b+1) for a,b in m['range_inclusive'])):
        a,total,name,line,changed = chart(y,mo,day,hour)
        hit = (name,line) == ('巽',5)
        if hit != (hour == 8 and a%24 == 21):
            raise ValueError((y,mo,day,hour))
        if hit:
            solutions.append((y,mo,day,hour,a,total,changed))
    check(len(solutions) == m['grid_matches'] == 189, 'grid')
    for i,key in ((0,'permissible_years_if_no_query_day'), (3,'hour_index'),
                  (4,'before_hour_sums'),(5,'totals')):
        check(sorted({s[i] for s in solutions}) == m[key], key)
    check(Counter(str(s[4]) for s in solutions) == m['hits_by_A'], 'sums')
    check({s[-1] for s in solutions} == {m['derived_only']['result']} == {'蛊'}, 'derived')
    def matches(start,end):
        return [[y,h] for y,mo,day,h,*_ in solutions if mo == 5 and start <= day <= end]
    check(matches(5,5) == m['same_day'] == load(984)['constraints']['wind_5'], 'prior')
    check(matches(6,6) == m['one_day_later'] == [[10,8]], 'next day')
    for n in (29,30):
        check(len(matches(5,n)) == m['within_fifth_month_from_day_5'][f'end_{n}'], n)
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
