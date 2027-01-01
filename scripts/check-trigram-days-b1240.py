"""Recompute branch membership. No date prediction or recoding of calendar months."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ORDER = '乾兌離震巽坎艮坤'
BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
STEMS = '甲乙丙丁戊己庚辛壬癸'


def prior(n):
    path, = (ROOT / 'docs').glob(f'*-B{n}.json')
    return json.loads(path.read_bytes())


def collect():
    grid = {k: {} for k in 'nqwfad'}
    for name, row in prior(958)['rows'].items():
        for key, site in row['sites'].items():
            # W has 午火年月日時. Do not read 火 as a branch or erase it in the source.
            mark, = re.findall(f'([{BRANCHES}]+)(?:火)?年月日時', site['reading'])
            grid[key][name] = [site['timing'], mark]
    for name, f, a, ftext, atext in prior(964)['timings']:
        for key, page, text in (('f', f, ftext), ('a', a, atext)):
            grid[key][name] = [page, text.split()[-1]]
    for name, loc, season, mark, other in prior(968)['table']:
        grid['d'][name] = [loc, mark]
    for name, records in prior(959)['branch_comparison'].items():
        for key in 'nqw':
            assert grid[key][name][1] == records[key]['time_column']
        assert records['k']['time_column'] is None
    return grid


def audit():
    cycle = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
    assert len(set(cycle)) == 60
    result = {}
    for key, table in collect().items():
        assert set(table) == set(ORDER)
        marks = {name: table[name][1] for name in ORDER}
        assert all(s and len(s) == len(set(s)) and set(s) <= set(BRANCHES)
                   for s in marks.values())
        reverse = {b: ''.join(name for name in ORDER if b in marks[name]) for b in BRANCHES}
        assert all(reverse.values())
        overlap = {b: v for b, v in reverse.items() if len(v) > 1}
        assert overlap == ({'午': '離巽', '未': '巽坤'} if key in 'nqad' else {})
        counts = {name: sum(day[1] in s for day in cycle) for name, s in marks.items()}
        assert sum(counts.values()) == sum(len(reverse[day[1]]) for day in cycle)
        result[key] = {'cells': table, 'overlap': overlap, 'days_per_trigram': counts,
                       'ambiguous_days': sum(day[1] in overlap for day in cycle)}
    assert {g for g in ORDER if len({v['cells'][g][1] for v in result.values()}) > 1} == {'巽'}
    return result


if __name__ == '__main__':
    computed = audit()
    assert computed == prior(1240)['data']['grid']
    print('PASS: 48 cells, 12 direct comparisons, 360 day positions')
