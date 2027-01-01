"""Cross-check B1272 by solving for admissible hours and date sums first."""
from collections import Counter
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def solve():
    weights = Counter(y+m+d for y,m,d in product(range(1,13), range(1,13), range(1,31)))
    out = []
    for u,l in product(range(1,9),repeat=2):
        dates = [a for a in range(3,55) if (a-u)%8 == 0 and (a-u-l)%6 == 0]
        if l%2:
            assert not dates
            continue
        assert dates
        for h in range(1,13):
            if (u+h-l)%8:
                continue
            j = (u+l+h-1)%6 + 1
            assert all((a+h-j)%6 == 0 for a in dates)
            out.append([u,l,j,h,dates,sum(weights[a] for a in dates)])
    assert len({tuple(r[:3]) for r in out}) == len(out) == 48
    assert sum(r[-1] for r in out) == 8826
    return out


if __name__ == '__main__':
    p, = (ROOT/'docs').glob('*-B1272.json')
    cases = solve()
    assert cases == json.loads(p.read_bytes())['data']['solutions']
    print(len(cases),sum(c[-1] for c in cases))
