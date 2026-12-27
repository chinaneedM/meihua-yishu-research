"""B1024. Exhaust the 8 x 8 ordered pairs for each hour. Use no outcomes."""
import json
from pathlib import Path
import runpy

b = runpy.run_path(str(Path(__file__).with_name('audit-stroke-inputs-b992.py')))
build, tri = b['build'], b['trigrams']
names = '乾兑离震巽坎艮坤'


def halves(row):
    bits = tri[row['lower']-1] + tri[row['upper']-1]
    ix = row['move']-1
    end = bits[:ix] + str(1-int(bits[ix])) + bits[ix+1:]
    name = lambda x: names[tri.index(x)]
    return [name(bits[2:5]), name(bits[1:4]), name(end[3:]), name(end[:3])]


def check():
    rows = {}
    for key, u, l, h, gua, move, changed, middle in [
        ('elder', 1, 5, 4, '姤', 4, '巽', '乾乾'),
        ('youth', 7, 3, 7, '贲', 5, '家人', '震坎'),
        ('ox', 8, 6, 7, '师', 3, '升', '坤震'),
        ('chicken', 5, 1, 4, '小畜', 4, '乾', '离兑'),
        ('branch', 3, 2, 5, '睽', 4, '损', '坎离'),
    ]:
        row = build(u, l, u+l+h)
        assert (row['original'], row['move'], row['result']) == (gua, move, changed)
        assert ''.join(halves(row)[:2]) == middle
        sums, targets = [], []
        for a in range(1, 9):
            for z in range(1, 9):
                other = build(a, z, a+z+h)
                if other['total'] == row['total']:
                    assert other['move'] == move
                    sums.append([a, z])
                    if other['result'] == changed:
                        targets.append([a, z])
        assert targets == [[u, l]]
        rows[key] = dict(hour=h, cast=row, positions=halves(row),
                         pairs_at_sum=sums, also_matching_result=targets)
    old, hen = rows['elder'], rows['chicken']
    assert old['pairs_at_sum'] == hen['pairs_at_sum'] and len(old['pairs_at_sum']) == 5
    assert old['cast']['result'] != hen['cast']['result']
    assert rows['youth']['positions'] == ['震', '坎', '巽', '离']
    assert rows['ox']['positions'] == ['坤', '震', '坤', '巽']
    return dict(order=['upper nuclear', 'lower nuclear', 'upper changed', 'lower changed'],
                rows=rows, tested=5*8*8)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
