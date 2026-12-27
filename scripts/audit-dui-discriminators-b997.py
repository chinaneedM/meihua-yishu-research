"""Compare textual labels only. Terms aligned by position are not dated intervals."""
from itertools import combinations
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
B994 = ROOT / 'docs/MING-DUI-SEASONS-AND-PREFACE-BOUNDARY-B994.json'
ORDER = '艮震巽离坤兑乾坎'
RANKS = '旺相胎没死休囚废'
# First four lines and second four lines of the printed lookup, read by columns.
ROWS = ('艮震巽离坤兑乾坎', '震巽离坤兑乾坎艮', '巽离坤兑乾坎艮震', '离坤兑乾坎艮震巽',
        '坤兑乾坎艮震巽离', '兑乾坎艮震巽离坤', '乾坎艮震巽离坤兑', '坎艮震巽离坤兑乾')
SPRING = dict(zip("木火水金土", "旺相休囚死", strict=True))


def check():
    prior = json.loads(B994.read_text(encoding="utf-8"))['calculation']
    terms = prior['assumed_axis']
    assert all(row == ORDER[i:]+ORDER[:i] for i, row in enumerate(ROWS))
    positions = [row.index('兑') for row in ROWS]
    table = {k: prior[k].replace('王', '旺')
             for k in ('normalized_ming', 'wuxing', 'keio_model')}
    table['duanyi'] = ''.join(RANKS[i] for i in positions)
    assert table['duanyi'] == '休死没胎相旺废囚'
    assert all(len(set(row)) == len(row) == 8 for row in table.values())
    common = [terms[i] for i in range(8) if len({s[i] for s in table.values()}) == 1]
    assert common == ['立夏', '夏至', '立秋', '秋分']
    # Distinguish *all four* with positions selected before looking at a reading.
    spans = {}
    for size in range(1, 9):
        for cells in combinations(range(8), size):
            codes = [''.join(row[i] for i in cells) for row in table.values()]
            if len(set(codes)) == len(table):
                spans['+'.join(terms[i] for i in cells)] = codes
        if spans:
            break
    assert set(spans) == {'立春+立冬', '立春+冬至', '春分+冬至'}
    assert sum(a == b for a, b in zip(table['duanyi'], table['normalized_ming'])) == 5
    # An explicit check using the printed example. No extrapolation of the Ming 兑 row.
    spring = {'坎': SPRING['水'], '震': SPRING['木']}
    cases = {}
    for name, order in [('解', '坎震'), ('屯', '震坎')]:
        cases[name] = dict(lower_first=order, four_seasons=''.join(spring[x] for x in order))
        for k, states in [('wuxing', '旺相胎没死囚废休'),
                          ('keio_model', '旺相胎没死囚休废'), ('duanyi', RANKS)]:
            cases[name][k] = ''.join(states[ORDER.index(x)] for x in order)
    assert cases['解'] == dict(lower_first='坎震', four_seasons='休旺',
                             wuxing='休相', keio_model='废相', duanyi='废相')
    assert cases['屯']['four_seasons'] == '旺休'
    return dict(positions=terms, table=table, common=common,
                code_order=list(table), shortest=spans, start_spring=cases)


if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
