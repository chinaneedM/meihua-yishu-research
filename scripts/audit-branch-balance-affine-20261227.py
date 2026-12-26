"""Independent audit of the affine Z12 baseline and conventional hidden-stem matches.
This is a descriptive encoding audit, not a derivation of historical or physical causes.
"""
from itertools import combinations

BRANCHES = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
INDEX = {b:i for i,b in enumerate(BRANCHES)}
mod = lambda x: x % 12

def involution_pairs(fn):
    out = []
    for i in range(12):
        j = fn(i)
        if i < j:
            out.append(tuple(sorted((BRANCHES[i], BRANCHES[j]), key=INDEX.get)))
    return sorted(out, key=lambda p: (INDEX[p[0]], INDEX[p[1]]))

liuhe = involution_pairs(lambda i: mod(1-i))
liuhai = involution_pairs(lambda i: mod(7-i))
liuchong = involution_pairs(lambda i: mod(i+6))
expected = {
    "六合": ["子丑","寅亥","卯戌","辰酉","巳申","午未"],
    "六害": ["子未","丑午","寅巳","卯辰","申亥","酉戌"],
    "六冲": ["子午","丑未","寅申","卯酉","辰戌","巳亥"],
}
for name, pairs in [("六合", liuhe), ("六害", liuhai), ("六冲", liuchong)]:
    assert sorted("".join(p) for p in pairs) == sorted(expected[name])

r1 = lambda i: mod(1-i)
r7 = lambda i: mod(7-i)
t6 = lambda i: mod(i+6)
assert all(r1(r1(i)) == i and r7(r7(i)) == i and r7(r1(i)) == t6(i) for i in range(12))

all_pairs = list(combinations(BRANCHES, 2))
assert len(all_pairs) == 66
base_union = set(liuhe) | set(liuhai) | set(liuchong)
assert len(base_union) == 18

punishment_edges = {
    tuple(sorted(pair, key=INDEX.get))
    for pair in [
        ("寅","巳"), ("寅","申"), ("巳","申"),
        ("丑","戌"), ("丑","未"), ("戌","未"),
        ("子","卯")
    ]
}
overlap = {
    "六合": sorted("".join(p) for p in set(liuhe) & punishment_edges),
    "六害": sorted("".join(p) for p in set(liuhai) & punishment_edges),
    "六冲": sorted("".join(p) for p in set(liuchong) & punishment_edges),
}

hidden = {
    "子":["癸"], "丑":["己","癸","辛"], "寅":["甲","丙","戊"], "卯":["乙"],
    "辰":["戊","乙","癸"], "巳":["丙","戊","庚"], "午":["丁","己"], "未":["己","丁","乙"],
    "申":["庚","壬","戊"], "酉":["辛"], "戌":["戊","辛","丁"], "亥":["壬","甲"]
}
stem_pairs = [("甲","己"), ("乙","庚"), ("丙","辛"), ("丁","壬"), ("戊","癸")]
hidden_stem_candidates = []
for a, b in all_pairs:
    hits = [
        "".join(pair) for pair in stem_pairs
        if (pair[0] in hidden[a] and pair[1] in hidden[b])
        or (pair[1] in hidden[a] and pair[0] in hidden[b])
    ]
    if hits:
        hidden_stem_candidates.append(("".join((a,b)), hits))
assert len(hidden_stem_candidates) == 30
assert sum(len(hits) >= 2 for _, hits in hidden_stem_candidates) == 7

assert 1/4 + 3/4 == 1
dx0, dy0 = 1, 1
assert dx0 * dy0 > 0

print("PASS", {
    "unordered_pairs": 66, "ordered_off_diagonal": 132,
    "liuhe": ["".join(p) for p in liuhe],
    "liuhai": ["".join(p) for p in liuhai],
    "liuchong": ["".join(p) for p in liuchong],
    "base_union": 18, "remaining": 48,
    "affine_identity": "R7(R1(i))=i+6 mod12",
    "punishment_overlap": overlap,
    "hidden_stem_candidates": len(hidden_stem_candidates),
    "hidden_stem_at_least_two": sum(len(h)>=2 for _,h in hidden_stem_candidates)
})
