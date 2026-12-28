"""Verify collation, day-count alternatives and twilight shifts independently."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'
ZHI = '子丑寅卯辰巳午未申酉戌亥'


def read(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    old = read('SONG-TERM-TABLE-B1051.json')['rows']
    audit = read('SONG-ARROWS-B1052.json')
    w = audit['witness']
    checks = 0

    def check(ok, msg):
        nonlocal checks
        if not ok:
            raise ValueError(msg)
        checks += 1

    registry = {r['id']: r for r in read('SOURCE-REGISTRY-R1.json')['sources']}
    check(registry[w['id']]['url'] == w['url'] and w['id'] == 'MH-S-2665', 'catalog')
    for i in range(86, 90):
        p = w['pages'][str(i)]
        check(f'/page{i}-1280px-' in p['url'] and len(p['sha256']) == 64
              and p['bytes'] > 300000, 'image')
    check(len(w['rows']) == len(old) == 24, 'terms')
    for j, (new, r) in enumerate(zip(w['rows'], old)):
        cols = [str(87+k//20)+('右' if k%20<10 else '左')+str(k%10+1)
                for k in (7+2*j, 8+2*j)]
        check(new['cols'] == cols and new['term'] == r['term'], 'location')
        nums = r['Q']['numbers'][:]
        if r['term'] == '穀雨':
            nums[3] = ['酉正', 2, 20]
        check(new['numbers'] == nums, 'field ' + r['term'])
        check(new['later_day_ke'] == r['Q']['later_day_ke'], 'annotation ' + r['term'])
    levels = [*range(40, 61), *range(59, 39, -1)]
    layer = audit['layers']
    check(len(set(levels)) == layer['distinct_lengths'] == 21 and
          len(levels) == layer['slots_including_return'] == 41 and
          len(levels)-1 == layer['transitions'], 'positions')
    for code in ('Q', 'M'):
        data = audit['model']['by_witness'][code]
        days = [sum(x*y for x,y in zip(r[code]['numbers'][0], (60,1))) for r in old]
        notes = [(i, 1 if d == '初' else d, k) for i,r in enumerate(old)
                 for col in r[code]['later_day_ke'] for d,k in col]
        check(len(notes) == layer['notes'] == 36 and len(set(notes)) == 36, 'notes')
        for up in (True, False):
            part = data['increase' if up else 'decrease']
            arr = [k for i, d, k in notes if (i < 12) == up]
            check(arr == part['targets'], 'order')
            ideal = levels[1:21] if up else levels[21:]
            check(list((Counter(ideal)-Counter(arr)).elements()) == part['absent']
                  and list((Counter(arr)-Counter(ideal)).elements()) == part['repeated'], 'gaps')
            check([[a,b] for a,b in zip(arr, arr[1:]) if (a>b if up else a<b)]
                  == part['reversals'], 'inversions')
        errors = {key: [] for key in notes}
        runs = []
        for gap, base in product((14,15,16), (0,1)):
            totals = [0]*6
            for i,d,k in notes:
                j = d-base
                if not 0 <= j <= gap:
                    continue
                start, end = days[i], days[(i+1)%24]
                sign = 1 if end > start else -1
                grid = [(gap-t)*start + t*end for t in range(gap+1)]
                diff = grid[j] - k*60*gap
                errors[i,d,k].append(Fraction(diff,gap))
                totals[0] += 1
                totals[1] += diff == 0
                totals[2] += abs(diff) <= 30*gap
                for col, cut in enumerate((0,30),3):
                    delta = [(x-k*60*gap)*sign+cut*gap for x in grid]
                    totals[col] += delta[0] <= 0 and next(
                        (t for t,v in enumerate(delta) if v >= 0), None) == j
                totals[5] += diff+300*gap == 0
            runs.append([gap, base, *totals])
        check(runs == data['sensitivity'], 'interpolation')
        never = [[old[i]['term'],d,k,str(min(v)),str(max(v))] for (i,d,k),v in errors.items()
                 if all(abs(a)>30 for a in v)]
        check(never == data['never_nearest'] and len(never) == 5, 'counterexamples')
    twilight = audit['twilight']
    half = Fraction(twilight['ke_each']) * 60
    check(half == twilight['fen_each'] == 150 and half*2 == twilight['net_day_change_ke']*60, 'units')

    def branch(t):
        return ZHI[int((t+250)//500) % 12]

    def absolute(mark):
        label, k, f = mark
        return 500*ZHI.index(label[0]) + 60*k+f

    for i,key in ((2,'earlier_dawn_Q'),(3,'later_dusk_Q')):
        terms = [r['term'] for r in old
                 if (t := absolute(r['Q']['numbers'][i])) is not None
                 and branch(t) != branch(t + (half if i == 3 else -half))]
        check(terms == twilight[key] and len(terms) == 9, key)
    a,b = map(absolute, old[0]['Q']['numbers'][2:])
    winter = [a-half, a, b, b+half]
    check(winter == twilight['winter_fen'] and list(map(branch,winter)) == twilight['winter_branches'], 'winter')
    print(f'B1052 {checks} checks passed')
    if checks != audit['verification']['checks']:
        raise ValueError('count')


if __name__ == '__main__':
    main()
