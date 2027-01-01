"""B1292. Identify which numbering tables satisfy selected independent constraints."""
from itertools import permutations, combinations
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
ORDER = '乾兑离震巽坎艮坤'
NAMES = '田王韩'
SLOTS = ['坎巽离兑坤巽','震离兑巽震震','巽震艮坤巽兑']


def sums(code):
    table = dict(zip(ORDER,code))
    return tuple(sum(table[t] for t in s) for s in SLOTS)


def compute():
    encoded = [(p,sums(p)) for p in permutations(range(1,9))]
    assert len(encoded)==40320
    out = {}
    for y in (22,27):
        target = (29,y,31)
        counts = {}
        for i in (1,2,3):
            for q in combinations(range(3),i):
                key = ''.join(NAMES[j] for j in q)
                fit = [p for p,z in encoded if all(z[j]==target[j] for j in q)]
                counts[key] = [len(fit),sum(p[3]==4 for p in fit),sum(p[2]==3 for p in fit),
                               sum(p[2:4]==(3,4) for p in fit)]
        assert key == NAMES
        out[str(y)] = dict(counts=counts,fit=[''.join(map(str,t)) for t in fit],
                           both=[''.join(map(str,t)) for t in fit if t[2:4]==(3,4)])
    assert out['22']['counts'][NAMES] == [11,2,5,1] and out['22']['both']==['12345678']
    assert out['27']['counts'][NAMES] == [14,5,2,2]
    other = sums([6,7,9,3,4,1,8,2])
    assert other == (27,29,28)
    return dict(variants=out,other_table=list(other))


if __name__=='__main__':
    result = compute()
    target = ROOT/'docs/HOUSE-NUMBERINGS-B1292.json'
    if target.exists():
        assert json.loads(target.read_text(encoding='utf8'))['data']['results'] == result
    print(result)
