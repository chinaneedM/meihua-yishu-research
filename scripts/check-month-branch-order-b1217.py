"""B1217: conditional month/branch identifiability. No dates or calendar library."""
from itertools import permutations
from math import factorial

BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
W = {2: '卯', 5: '午', 8: '酉', 11: '子'}


def fits(mapping, anchors):
    return all(mapping[m-1] == z for m, z in anchors.items())


def candidates(anchors):
    free = [z for z in BRANCHES if z not in anchors.values()]
    for order in permutations(free):
        it = iter(order)
        yield ''.join(anchors[m] if m in anchors else next(it) for m in range(1, 13))


def regular(anchors):
    return [row for start in range(12) for step in (1, -1)
            if fits(row := ''.join(BRANCHES[(start + step * k) % 12]
                                    for k in range(12)), anchors)]


def verify():
    c = [0, 0, 0, 0]
    first = set()
    for row in candidates(W):
        c[0] += 1
        if set(row[2:4]) != set('辰巳'):
            continue
        c[1] += 1
        if set(row[8:10]) != set('戌亥'):
            continue
        c[2] += 1
        if row[11] not in '丑寅':
            continue
        c[3] += 1
        first.add(row[0])
    assert c == [factorial(8), 2 * factorial(6), 4 * factorial(4), 8 * factorial(3)]
    assert first == set('丑寅未申')
    target = '寅卯辰巳午未申酉戌亥子丑'
    assert len(regular({2:'卯'})) == 2
    assert regular(W) == [target]
    assert regular({m:z for m,z in W.items() if m != 2}) == [target]
    assert not regular({3:'卯', 5:'午', 8:'酉', 11:'子'})
    assert {target[m-1] for m in (3,4)} == set('辰巳')
    assert {target[m-1] for m in (9,10)} == set('戌亥')
    return c, ''.join(z for z in BRANCHES if z in first), target


if __name__ == '__main__':
    print(verify())
