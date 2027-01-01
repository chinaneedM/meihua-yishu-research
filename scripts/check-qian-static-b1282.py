"""B1282. Count named trigrams by diagram or by distinct line inputs."""
from collections import Counter
from pathlib import Path
import json
import runpy

ROOT = Path(__file__).resolve().parents[1]
M = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))
T = dict(zip(M['TRI'], '乾兑离震巽坎艮坤'))
L = M['lines']()
WINDOWS = (3, 0, 2, 1, 3, 0)


def trace(word, moving):
    rows = []
    for i, start in enumerate(WINDOWS):
        changed = i >= 4 and start <= moving < start + 3
        bits = ''.join(str(int(word[j]) ^ int(changed and j == moving))
                       for j in range(start, start + 3))
        rows.append((start, bits, T[bits]))
    full = ''.join(r[2] for r in rows)
    once = full[:4] + full[4 + int(moving < 3)]
    # Keep both states of the changing half. Overlapping windows are distinct.
    unique = ''.join(r[2] for r in dict.fromkeys(rows))
    assert once == unique and len(once) == 5
    still = full[int(moving >= 3)]
    assert full.count(still) == once.count(still) + 1
    return full, once, still


def compute():
    assert len(L) == len(set(L.values())) == 64
    stats = {'乾': Counter(), '乾兑': Counter()}
    cases, three = {}, []
    for h, x in L.items():
        for n in range(1, 7):
            a, b, static = trace(x, n - 1)
            for names, tally in stats.items():
                i, j = [sum(t in names for t in z) for z in (a, b)]
                assert i - j == (static in names)
                tally[f'{i}/{j}'] += 1
                if names == '乾' and (i, j) == (3, 2):
                    three.append(h + str(n))
            if (h, n) in [('姤', 4), ('姤', 5), ('小畜', 4)]:
                cases[h + str(n)] = dict(full=a, once=b, static=static)
    for names, tally in stats.items():
        assert sum(tally.values()) == 384
        assert sum(v for k, v in tally.items() if k[0] != k[2]) == 48 * len(names)
    assert cases['小畜4'] == dict(full='巽乾离兑乾乾', once='巽乾离兑乾', static='乾')
    return dict(cases=cases, full_over_once=stats, qian_three_to_two=sorted(three))


if __name__ == '__main__':
    result = compute()
    target = ROOT / 'docs/QIAN-STATIC-SIDE-COUNTS-B1282.json'
    if target.exists():
        assert json.loads(target.read_text(encoding='utf-8'))['data']['results'] == result
    print(json.dumps(result, ensure_ascii=False))
