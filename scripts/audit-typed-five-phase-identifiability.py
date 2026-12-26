"""Research-only typed relation and structural identifiability checks."""
from collections import defaultdict
from fractions import Fraction as F
import json

NAMES = ('木', '火', '土', '金', '水')
STEPS = {'生': 1, '克': 2, '扶': -1, '抑': 1}
N = len(NAMES)


def rank(rows):
    a = [[F(x) for x in row] for row in rows]
    r = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        d = a[r][j]
        a[r] = [x / d for x in a[r]]
        for i in range(len(a)):
            if i != r:
                d = a[i][j]
                a[i] = [x - d*y for x, y in zip(a[i], a[r])]
        r += 1
    return r


def basis(step, sign):
    return [sign * (int(i == (j+step) % N) - int(i == j))
            for i in range(N) for j in range(N)]


def generator(theta):
    cols = [basis(1, 1), basis(2, -1), basis(-1, 1), basis(1, -1)]
    return [sum(c*t for c, t in zip(row, theta)) for row in zip(*cols)]


def advance(x, mat):
    return [x[i] + F(1, 10)*sum(mat[i*N+j]*x[j] for j in range(N))
            for i in range(N)]


def audit():
    rows = [(i, (i+d) % N, label) for i in range(N) for label, d in STEPS.items()]
    by_pair = defaultdict(list)
    for i, j, label in rows:
        by_pair[i, j].append(label)
    collisions = [(i, j) for (i, j), labels in by_pair.items() if len(labels) > 1]
    missing = [(i,j) for i in range(N) for j in range(N) if i != j and (i,j) not in by_pair]
    assert len(rows) == 20 and len(by_pair) == 15
    assert len(collisions) == len(missing) == 5
    assert all(by_pair[p] == ['生', '抑'] for p in collisions)
    assert all((j-i) % N == 3 for i,j in missing)
    cols = [basis(1,1), basis(2,-1), basis(-1,1), basis(1,-1)]
    design = list(zip(*cols))
    assert rank(design) == 3
    assert rank(design + [(0,0,0,1)]) == 4
    assert all(sum(a*b for a,b in zip(row, (1,0,0,1))) == 0 for row in design)
    p, q = (2,1,1,1), (4,1,1,3)
    a,b = generator(p),generator(q)
    assert a == b
    pa,pb = generator((*p[:3],0)),generator((*q[:3],0))
    assert pa != pb
    x = [F(1), F(0), F(0), F(0), F(0)]
    ya,yb = x[:],x[:]
    for _ in range(10):
        ya,yb = advance(ya,a),advance(yb,b)
        assert ya == yb
    assert advance(x,pa) != advance(x,pb)
    return dict(result='PASS',typed_edges=20,ordered_pairs=15,collisions=5,unrepresented_nonself_pairs=5,
                generator_design_rank=3,parameter_count=4,rank_with_direct_h_measurement=4,
                null_direction=[1,0,0,1],parameter_sets=[p,q],equal_generator_entries=25,
                equal_synthetic_euler_steps=10,selective_h_zero_differs=True,
                scope='Conditional models only; no measured strengths, history or divination efficacy.')


if __name__ == '__main__':
    print(json.dumps(audit(),ensure_ascii=False,separators=(',',':')))
