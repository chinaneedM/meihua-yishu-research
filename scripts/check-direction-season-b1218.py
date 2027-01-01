"""B1218: compare two layouts. Equal spacing is a test assumption."""
from itertools import product
import json
from pathlib import Path

RING = '子丑寅卯辰巳午未申酉戌亥'
# Compass bearings from the separate direction passage (W85), north first.
DIRECTIONS = '坎艮震巽離坤兌乾'
# Only groups immediately qualifying the year/month/day/time phrase in W34-52.
LISTED = dict(zip('乾坤震巽坎離艮兌', ['戌亥','未申','卯','辰巳','子','午','丑寅','酉']))


def predict(north, step):
    out = {t:set() for t in DIRECTIONS}
    for j in range(12):
        # 24 ticks, 2 ticks per branch, 3 ticks per direction.
        d = [min((2*j-3*k) % 24, (3*k-2*j) % 24) for k in range(8)]
        assert d.count(min(d)) == 1
        out[DIRECTIONS[d.index(min(d))]].add(RING[(north + j * step) % 12])
    return out


def verify():
    source = Path(__file__).resolve().parents[1] / 'docs/MONTH-ORDER-WITHOUT-BOUNDARY-B1217.json'
    rows = json.loads(source.read_text())['data']['views']
    assert len(rows) == 8 and {r['selected'][0] for r in rows} == set(LISTED)
    for r in rows:
        text = r['selected'].replace('午火年', '午年')
        assert LISTED[text[0]] + '年月日時' in text
    def matching(target):
        return [(n, d) for n,d in product(range(12), (1,-1))
                if predict(n,d) == target]
    listed = {t:set(v) for t,v in LISTED.items()}
    assert matching(listed) == [(0,1)]
    assert matching(dict(listed, 坤=set('辰戌丑未'))) == []
    assert sum(len(v) for v in listed.values()) == len(set().union(*listed.values())) == 12
    assert listed['坤'] & set('辰戌丑未') == {'未'}
    return '8/8 groups, 12/12 labels, 1/24 orientations, 0/24 with earth months'


if __name__ == '__main__':
    print(verify())
