"""B995. Structural distinctions between two nuclear positions, without outcomes."""
from collections import Counter
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
hexes = runpy.run_path(str(HERE / 'audit-month-body-b973.py'))
roles = runpy.run_path(str(HERE / 'audit-loss-roles-b987.py'))
TRI = dict(zip(hexes['TRI'], roles['NAMES'], strict=True))
CASES = [('贲', 5), ('师', 3), ('小畜', 4), ('睽', 4), ('损', 5),
         ('姤', 5), ('革', 1)]


def check():
    lines = hexes['lines']()
    reverse = {bits: name for name, bits in lines.items()}
    counts, anchor = Counter(), {}
    for name, move, body, use, end, changed, _, before, after in roles['enumerate_rows']():
        bits = lines[name]
        low, high = bits[1:4], bits[2:5]
        # Extract the same two triples independently as little-endian bits.
        mask = int(bits[::-1], 2)
        assert int(low[::-1], 2) == (mask >> 1) & 7
        assert int(high[::-1], 2) == (mask >> 2) & 7
        lo, hi = TRI[low], TRI[high]
        rel = [roles['relation'](body, x) for x in (lo, hi)]
        near, far = rel if move < 4 else rel[::-1]
        if lo == hi:
            counts['same_trigram'] += 1
        elif rel[0] == rel[1]:
            counts['different_same_element'] += 1
        else:
            counts['different_relation'] += 1
        assert (rel[0] == rel[1]) == (roles['ELEMENT'][lo] == roles['ELEMENT'][hi])
        if (name, move) in CASES:
            anchor[name] = dict(move=move, body=body, use=use, result=end,
                                changed=changed, nuclear=reverse[low+high],
                                lower=lo, upper=hi, by_position=[before, *rel, after],
                                moving_half=near, fixed_half=far)
    assert sum(counts.values()) == 384
    # For each four-bit inner pattern there are four possible outer pairs.
    assert counts['same_trigram'] == 2 * 4 * 6
    assert len(anchor) == len(CASES)
    assert anchor['师']['nuclear'] == anchor['损']['nuclear'] == '复'
    assert anchor['师']['by_position'][1:3] == ['用克体', '比和']
    assert anchor['损']['by_position'][1:3] == ['体克用', '用生体']
    assert anchor['睽']['by_position'][:3] == ['用克体', '用克体', '体生用']
    assert anchor['贲']['fixed_half'] == anchor['睽']['fixed_half'] == '用克体'
    assert anchor['小畜']['moving_half'] == '用克体'
    assert anchor['姤']['nuclear'] == '乾'
    assert anchor['革']['nuclear'] == '姤'
    return dict(scope='64 x 6, single change, ordinary inner lines 234 and 345',
                groups=dict(counts), examples=anchor)


if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False, indent=2))
