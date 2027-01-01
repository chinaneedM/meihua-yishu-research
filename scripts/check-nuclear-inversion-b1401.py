"""Verify inversion from the changed figure and the two original nuclear trigrams.
The first (bottom) line is bit zero. Does not special-case Qian or Kun.
"""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import json
from pathlib import Path


def nuclear(x):
    return ((x >> 1) & 7, (x >> 2) & 7)


def check():
    windows = defaultdict(list)
    for w in range(16):
        windows[tuple(sorted(nuclear(w << 1)))].append(w)
    assert len(windows) == 15
    assert [v for v in windows.values() if len(v) > 1] == [[5, 10]]
    hist = Counter()
    for changed in range(64):
        observed = defaultdict(set)
        for i in range(6):
            base = changed ^ (1 << i)
            observed[tuple(sorted(nuclear(base)))].add((base, i + 1))
        for pair in combinations_with_replacement(range(8), 2):
            possible = set()
            for original_mid in windows.get(pair, ()):
                diff = ((changed >> 1) & 15) ^ original_mid
                if diff.bit_count() == 1:
                    line = diff.bit_length() + 1
                    possible.add((changed ^ (1 << (line - 1)), line))
                elif not diff:
                    possible.update([(changed ^ 1, 1), (changed ^ 32, 6)])
            assert possible == observed.get(pair, set())
            assert len({nuclear(b) for b, _ in possible}) <= 1
            if len(possible) == 2:
                assert {i for _, i in possible} == {1, 6}
            hist[len(possible)] += 1
    assert hist == {0: 1984, 1: 256, 2: 64}
    return [hist[i] for i in range(3)]


if __name__ == "__main__":
    p = Path(__file__).resolve().parents[1] / "docs" / "READING-BACK-FROM-THE-CHANGED-FIGURE-B1401.json"
    assert check() == json.loads(p.read_text(encoding="utf-8"))["data"]["counts"]
    print("PASS B1401: all 2304 input pairs checked, including incompatible records")
