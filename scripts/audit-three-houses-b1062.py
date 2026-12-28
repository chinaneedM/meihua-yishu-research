"""Infer hour candidates separately for each house before imposing a shared time."""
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
    d = load(1062)
    prev = load(963)
    rules = d['rules_under_test']
    calc = runpy.run_path(str(HERE / 'audit-household-month-b962.py'))
    cast = calc['cast']
    checks = 0

    def check(ok, reason):
        nonlocal checks
        if not ok:
            raise ValueError(reason)
        checks += 1

    for k, pages in [('H',[16,54,55,56]), ('W',[66,95,96])]:
        x,y = d['witnesses'][k], prev['originals'][k]
        check(x['url'] == (y.get('file_url') or y.get('url')), k)
        check(x['sha256'] == y['sha256'] and x['bytes'] == y['bytes'], k)
        check(x['viewed'] == pages, k)
    check(any(x['physicalPage'] == 16 and x['resolution'] == '250x355'
              for x in load(161)['images']), 'old image')
    check('横白带' in d['readings'][4]['H'] and '所占之家' in d['readings'][4]['W'], 'gap')
    check('小冠' in d['readings'][1]['H'] and '二姓' in d['readings'][2]['W'], 'supplement')
    short = [x for x in load(949)['passages'] if x['topic'] == '婚姻']
    check(len(short) == len(d['via_B949']) == 3, 'short versions')
    for a,b in zip(short,d['via_B949']):
        check(a['source_id'] == b['source'] and a['page'] == b['page'], b)
        check(a['title_column'] == b['start'] and a['body_columns'][-1]['column'] == b['end'], b)
        check(b['title'] == (a.get('title') or a.get('title_reading')) == '婚姻占第四', b)
    check(all(x is None for x in d['controls'].values()), 'unknowns')
    check(rules['base'] == [3,12,1] and sum(rules['base']) == 16, 'base')
    check(rules['domain_hours'] == [1,12] and rules['domain_strokes'] == [1,48], 'domain')
    trials = prev['test']['trials']
    rows = rules['rows']
    check([r['s'] for r in rows] == [4,6,21], 'reported numbers')
    for j,r in enumerate(rows):
        x = trials[j]
        target,changed,inner = x['target_primary_changed_inner']
        check([r['upper'],r['lower']] == target and r['label'] == x['label'], j)
        check(calc['layout'](target,r['line'])['changed'] == changed, j)
        check(cast(12,r['s'],7) == x['derived'], j)
        hours = []
        for h in range(1,13):
            possible = cast(12,r['s'],h)['primary'] == target
            check(possible == ((target[1]-target[0]-h)%8 == 0), (j,h))
            if possible:
                hours.append(h)
        check(hours == r['hour_candidates'] == [7], j)
        choices = []
        for n in range(1,49):
            p = cast(12,n,7)
            ok = [p[key] for key in ('primary','changed','inner')] == [target,changed,inner]
            check(ok == ((n-r['s'])%24 == 0), (j,n))
            if ok:
                choices.append(n)
        check(choices == r['surname_additions_1_to_48'], j)
        check(r['unsurnamed_upper'] == cast(12,0)['primary'][0] == 8, j)
        check(r['only_time_lower'] == 7, j)
    check(rules['H31'] == cast(12,31,7) == trials[3]['derived'], 'H')
    check(rules['H31']['primary'] == [7,6] and rules['H31']['moving'] == 6, 'H numbers')
    check(rules['H31']['six_sum'] == 39 and trials[2]['derived']['six_sum'] == 31, 'roles of 31')
    check([r['upper'] for r in rows[:2]] == [4,6], 'does not depend on Han')
    no_name = {h:cast(12,0,h)['primary'] for h in range(1,13)}
    wanted = [[r['upper'],r['lower']] for r in rows]
    hits = sum([no_name[h] for h in hs] == wanted for hs in product(no_name,repeat=3))
    check(hits == rules['matching_triples_without_surname'] == 0, 'changing hours only')
    check(sum(x[1] == 7 for x in wanted) == rules['only_time_lower_matches_at_wu'] == 0, 'hour alone')
    check(d['ledger']['new_cases'] == d['ledger']['new_page_coverage'] == 0, 'scope')
    print(f'B1062 PASS {checks} checks / 1728 assignments / 3 upper-lower differences')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
