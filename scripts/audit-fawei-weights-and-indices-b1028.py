"""B1028. Recover the per-line values from aggregate numbers, independent of names."""
from math import comb
import json

EARLY = dict(zip("乾兑离震巽坎艮坤", range(1, 9)))
LATER = dict(zip("坎坤震巽乾兑艮离", [1, 2, 3, 4, 6, 7, 8, 9]))
PRINTED = [672, 688, 704, 720, 736, 752, 768]


def check():
    yin, r0 = divmod(PRINTED[0], 6)
    yang, r6 = divmod(PRINTED[6], 6)
    assert (yin, yang, r0, r6) == (112, 128, 0, 0)
    assert all(PRINTED[i+1] - PRINTED[i] == yang-yin == 16 for i in range(6))
    tests = []
    for i, expected in enumerate(PRINTED):
        alt = (6-i)*yin + i*129
        assert (6-i)*yin + i*yang == expected and alt-expected == i
        tests.append([i, comb(6, i), expected, alt])
    assert sum(row[1] for row in tests if row[2] != row[3]) == 63
    assert [LATER[g] for g in EARLY] == [6, 7, 9, 3, 4, 1, 8, 2]
    assert set(LATER.values()).isdisjoint({5, 10})
    # Guide 34: labels stay fixed, only the summation dictionary changes.
    totals = [d["坤"]+d["巽"]+9 for d in [EARLY, LATER]]
    assert totals == [22, 15]
    return dict(columns=["yang_count", "number_of_figures", "with_128", "with_129"],
                rows=tests, inferred_weights=[yang, yin], early=EARLY, later=LATER,
                attached={"5": "艮", "10": "坤"}, comparison_sums=totals)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
