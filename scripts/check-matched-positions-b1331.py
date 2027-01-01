"""Count indistinguishable diagrams and rederive them by changing back from the target."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import runpy

src = runpy.run_path(str(Path(__file__).with_name('check-house-conditions-b1286.py')))
L = src['L']
names = {v: k for k, v in L.items()}
assert len(names) == 64


def flip(w, j):
    return w[:j] + str(1 - int(w[j])) + w[j+1:]


def windows(w):
    return sorted(w[k:k+3] for k in range(4))


def classes(keep_body, keep_target):
    bins = defaultdict(list)
    for h, n, z, t, _ in src['catalog']():
        key = (''.join(sorted(z)), t if keep_body else '', z[4:] if keep_target else '')
        bins[key].append((h, n))
    return bins


def check():
    hist = {}
    for body, end in product([False, True], repeat=2):
        bins = classes(body, end)
        hist[str(int(body)) + str(int(end))] = dict(sorted(Counter(map(len, bins.values())).items()))
    assert hist == {'00': {1:184, 2:52, 3:24, 4:6}, '10': {1:196, 2:46, 3:24, 4:6},
                    '01': {1:368, 2:8}, '11': {1:376, 2:4}}
    expected = {b: {tuple(sorted(gr)) for gr in classes(b, True).values() if len(gr) > 1}
                for b in [False, True]}
    actual = {False:set(), True:set()}
    rows = []
    signatures = [tuple(int(0 <= j-k < 4) for k in range(3)) for j in range(6)]
    assert [p for p in combinations(range(6), 2) if signatures[p[0]] == signatures[p[1]]] == [(2,3)]
    for bits in product('01', repeat=6):
        w = ''.join(bits)
        for i, j in combinations(range(6), 2):
            a, b = flip(w, i), flip(w, j)
            eq = windows(a) == windows(b)
            assert eq == ((i, j) == (2,3) and w == w[::-1])
            if not eq:
                continue
            pair = tuple(sorted([(names[a], i+1), (names[b], j+1)]))
            same = w[:3] == w[3:]
            actual[False].add(pair)
            if same:
                actual[True].add(pair)
            rows.append([names[w], w, pair, same])
    assert actual == expected
    return dict(hist=hist, reverse_checks=64*15, signature=signatures, pairs=rows)


if __name__ == '__main__':
    print('B1331 PASS', check()['pairs'])
