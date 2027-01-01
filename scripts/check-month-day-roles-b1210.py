"""B1210: branch roles under the W84–85 and W90 readings, not a predictor."""
from collections import Counter
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
ORDER = json.loads((ROOT / 'docs/PHILOLOGY-MONTH-DAY-AND-DIRECTION-B1093.json').read_text())['order']
STATE = {b: (strong, weak) for group, strong, weak in ORDER for b in group}
GENERATES = dict(zip('木火土金水', '火土金水木'))
CONTROLS = dict(zip('木火土金水', '土金水木火'))
TRIGRAM = dict(zip('震巽離坤艮乾兌坎', '木木火土土金金水'))


def roles(body):
    return {'本体': body,
            '生体': next(e for e in GENERATES if GENERATES[e] == body),
            '克体': next(e for e in CONTROLS if CONTROLS[e] == body)}


def reading(branch, element):
    strong, weak = STATE[branch]
    return '旺' if element == strong else '衰' if element == weak else '未列'


def contrast(month, day, body):
    result = {}
    for role, element in roles(body).items():
        pair = (reading(month, element), reading(day, element))
        if set(pair) == {'旺', '衰'}:
            preferred = '衰' if role == '克体' else '旺'
            result[role] = (element, *pair, '月' if pair[0] == preferred else '日')
    return result


def verify():
    assert set(STATE) == set('子丑寅卯辰巳午未申酉戌亥')
    assert all(CONTROLS[s] == w for s, w in STATE.values())
    assert {k: contrast('辰', '子', v) for k, v in [('坎', '水'), ('震', '木'), ('離', '火')]} == {
        '坎': {'本体': ('水', '衰', '旺', '日')},
        '震': {'生体': ('水', '衰', '旺', '日')},
        '離': {'克体': ('水', '衰', '旺', '月')}}
    assert contrast('辰', '丑', '水') == contrast('辰', '申', '水') == {}
    counts = Counter()
    for m, d, t in product(STATE, STATE, TRIGRAM):
        b = TRIGRAM[t]
        r = contrast(m, d, b)
        # Independently intersect only listed elements, eliminating same-state pairs.
        switched = (set(STATE[m]) & set(STATE[d])) if STATE[m] != STATE[d] else set()
        assert len(switched) <= 1
        assert {x[0] for x in r.values()} == switched & set(roles(b).values())
        backwards = contrast(d, m, b)
        assert len(r) <= 1 and set(r) == set(backwards)
        for role, (e, x, y, choice) in r.items():
            assert backwards[role] == (e, y, x, '月' if choice == '日' else '日')
        counts[next(iter(r), '无直接反转')] += 1
    assert sum(counts.values()) == 12 * 12 * 8
    # For target e to reverse, one branch supports e and the other its controller.
    # This closed count weights by trigrams, not just five element names.
    size = Counter(strong for strong, weak in STATE.values())
    expected = Counter()
    for body in TRIGRAM.values():
        for role, target in roles(body).items():
            expected[role] += 2 * size[target] * size[roles(target)['克体']]
    assert all(counts[k] == expected[k] for k in expected)
    return dict(counts)


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, sort_keys=True))
