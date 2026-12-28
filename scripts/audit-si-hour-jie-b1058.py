"""Recompute the gloss while keeping the date and the line convention explicit."""
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'


def load(filename):
    return json.loads((DOCS / filename).read_bytes())


def main():
    d = load('SI-HOUR-AND-JIE-B1058.json')
    old = load('SI-HOUR-AND-SEVEN-MINIMUM-B1004.json')
    prev = load('CHAIR-AND-PILLOW-B1057.json')
    build = runpy.run_path(str(HERE / 'audit-stroke-inputs-b992.py'))['build']
    checks = 0

    def check(value, where):
        nonlocal checks
        if not value:
            raise ValueError(where)
        checks += 1

    images = d['witnesses']['T']['images']
    for n in ['19','20','22']:
        check(images[n] == prev['witnesses']['T']['images'][n], n)
    for n in ['32','38']:
        check(images[n] == old['witnesses']['t']['images'][n], n)
    for n,prefix in [('31','95256f671f89'),('33','6869269c27b6'),('71','35c156e2c7dd'),
                     ('89','c75f3b9344ca'),('92','51b01520ca83')]:
        check(images[n]['sha256'].startswith(prefix) and images[n]['canvas'].endswith('p'+n), n)
    r = d['witnesses']['R']
    check(r['sha256'] == old['witnesses']['R']['sha256'], 'Korean file')
    check(r['viewed'] == [36,37,41,42,61,62,63,75], 'physical pages')
    check(len(set(d['new_views'])) == d['ledger']['new_page_coverage'] == 9, 'page count')
    m = d['model']
    check([m[k] for k in ('year_branch','year','month','day','hour_branch')] ==
          ['卯',4,4,14,'巳'], 'fixed conditions')
    check(m['subject'] is None and m['printed_addition'] is None, 'unknowns')
    check(m['target'] == dict(upper=6,lower=2,move=2), 'Jie second line')
    check('四日巳時' in d['passages'][2][2] and '水澤節ノ二爻變' in d['passages'][2][2], 'reading')
    target = (6,2,2)

    def signature(s,h,reduced=False):
        u, l = (s % 8 or 8), ((s+h) % 8 or 8)
        t = u+l if reduced else s+h
        return u, l, t % 6 or 6

    for key,h,expected in [('order',6,('屯',4,'随')),('four',4,('节',2,'屯')),
                           ('bell_product',54,('屯',4,'随'))]:
        row = d['casts'][key]
        check(row == dict(hour=h,**build(22,22+h,22+h)), key)
        check((row['original'],row['move'],row['result']) == expected, key)
    check(d['casts']['four']['result'] == d['casts']['order']['original'], 'role collision')
    for row in d['date_controls']:
        s, h = 8+row['day'], row['hour']
        check(row == dict(day=s-8,hour=h,**build(s,s+h,s+h)), (s,h))
    check({(v['day'],v['hour']) for v in d['date_controls']} ==
          {(i,j) for i in [4,14,24] for j in (4,6)}, 'test dates')
    inv = d['inverse']
    hours = range(1,13)
    for index,key in [(1,'lower_only'),(2,'line_only')]:
        check([h for h in hours if signature(22,h)[index] == 2] == inv[key], key)
    for reduced, key, fixed in [(False,'variable_day','full_hour'),(True,'reduced_variable_day','reduced_hour')]:
        matches = []
        for day in range(1,31):
            for h in hours:
                s = day+8
                u, l, line = signature(s,h,reduced)
                calc = build(s,s+h,u+l if reduced else s+h)
                check((calc['upper'],calc['lower'],calc['move']) == (u,l,line), (day,h,reduced))
                if calc['original'] == '节' and calc['move'] == 2:
                    matches.append([day,h])
        check(inv[key] == matches, key)
        check(inv[fixed] == [h for day,h in matches if day == 14], fixed)
    check(inv['full_hour'] == [4] and inv['reduced_hour'] == [4,12], 'method dependence')
    check(inv['variable_day'] == [[6,12],[14,4],[30,12]], 'inverse')
    check(inv['full_residue_mod24'] == 4 and inv['subtotal_period'] == 24, 'period')
    for h in range(1,97):
        check((signature(22,h) == target) == (h%24 == 4), h)
    for s in range(1,25):
        check(signature(s,6) == signature(s,54) == signature(s+24,6), s)
        check(signature(s,6)[:2] != (6,2), s)
    check(inv['fixed_six_hits'] == 0, 'impossible even before the line test')
    totals = [0,0,0]
    tied = []
    branches = '子丑寅卯辰巳午未申酉戌亥'
    check(len(d['cross_checks']) == 9, 'cases')
    for j,row in enumerate(d['cross_checks']):
        orig = old['calculation']['annotated_cases'][j]
        check(all(row[k] == v for k,v in orig.items()), row['title'])
        check(row['R'] == old['readings']['locators_by_case'][j], 'loc')
        i = branches.index(row['branch'])
        products = [9,18,27,36,45,54]*2
        nums = [row['base']+v for v in (i+1, 9-i%6, products[i])]
        check(nums == [row[k] for k in ('printed','drum_control','bell_product_control')], j)
        check(row['bell_same_line'] == (nums[0]%6 == nums[2]%6), j)
        check(row['bell_same_lower_if_time_used'] == (nums[0]%8 == nums[2]%8), j)
        for k,x in enumerate(nums):
            totals[k] += int(x == row['printed'])
        if nums[1] == nums[0]:
            tied.append(row['title'])
    check(d['totals'] == dict(ordinal=totals[0],drum=totals[1],bell_product=totals[2],
                              distinguishing=9-len(tied),unresolved=tied), 'counterexamples')
    check(totals == [9,2,0] and tied == ['南来少女','枯枝'], 'nine printed totals')
    check(d['ledger']['new_predictive_validation'] == d['ledger']['new_rules'] == 0, 'limits')
    print(f'B1058 PASS {checks} checks / 720 combinations / 9 printed sums')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
