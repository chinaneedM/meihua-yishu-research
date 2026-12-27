"""How much does substituting a changed trigram alter the original relation?
Conditional on one moving line. All rows are structural, never observed cases.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
NAMES = "乾兑离震巽坎艮坤"
DIRECTIONS = dict(zip(NAMES, "西北 西 南 东 东南 北 东北 西南".split(), strict=True))
ELEMENT = dict(zip(NAMES, "金金火木木水土土", strict=True))
ORDER = ("比和", "体生用", "体克用", "用克体", "用生体")


def relation(body, other):
    cycle = "木火土金水"
    return ORDER[(cycle.index(ELEMENT[other]) - cycle.index(ELEMENT[body])) % 5]


def enumerate_rows():
    base = runpy.run_path(str(ROOT / "scripts/audit-month-body-b973.py"))
    mapping = base["lines"]()  # bottom line first
    tri = dict(zip(base["TRI"], NAMES, strict=True))
    reverse = {code: name for name, code in mapping.items()}
    assert len(reverse) == 64 and all(mapping[n] == bits * 2 for bits, n in tri.items())
    assert len(set(DIRECTIONS.values())) == 8
    # Lookup by the local line within the moving trigram, independently of the bits.
    flip = dict(zip(NAMES, ("巽离兑", "坎震乾", "艮乾震", "坤兑离",
                           "乾艮坎", "兑坤巽", "离巽坤", "震坎艮"), strict=True))
    for name, bits in mapping.items():
        for i in range(6):
            start = 3 * (i // 3)
            fixed = 3 - start
            changed = bits[:i] + str(1 - int(bits[i])) + bits[i+1:]
            body = tri[bits[fixed:fixed+3]]
            use = tri[bits[start:start+3]]
            end = tri[changed[start:start+3]]
            assert end == flip[use][i % 3] and tri[changed[fixed:fixed+3]] == body
            yield (name, i + 1, body, use, reverse[changed], end, DIRECTIONS[end],
                   relation(body, use), relation(body, end))


def summarize(rows):
    cells = Counter((r[7], r[8]) for r in rows)
    same = sum(cells[x, x] for x in ORDER)
    assert same == sum(ELEMENT[r[3]] == ELEMENT[r[5]] for r in rows)
    return dict(total=len(rows), unchanged=same, changed=len(rows)-same,
                same_direction_as_static=sum(r[2] == r[5] for r in rows),
                counts=[[cells[x, y] for y in ORDER] for x in ORDER])


def check():
    all_rows = list(enumerate_rows())
    assert len(set(r[:2] for r in all_rows)) == 384
    by_start, by_end = defaultdict(set), defaultdict(set)
    recover = {}
    by_side, either_side = defaultdict(set), defaultdict(set)
    for name, pos, body, use, result, end, direction, before, after in all_rows:
        by_start[name, pos <= 3].add(direction)
        by_end[result, pos <= 3].add(use)
        by_side[result, pos <= 3].add(before)
        either_side[result].add(before)
        key = (result, pos <= 3, before)
        assert key not in recover
        recover[key] = (name, pos)
    assert len(recover) == 384
    assert recover["未济", True, "用生体"] == ("鼎", 3)
    assert ("未济", True, "比和") not in recover
    assert ("未济", True, "用克体") not in recover
    assert Counter(map(len, either_side.values())) == {3: 16, 4: 48}
    assert Counter(map(len, by_side.values())) == {3: 128}
    assert all(len(d) == 128 and set(map(len, d.values())) == {3} for d in (by_start, by_end))
    # Hide the moving side but keep the original relation, including absent keys.
    inverse_counts = Counter(sum((n, low, rel) in recover for low in (True, False))
                             for n in either_side for rel in ORDER)
    assert inverse_counts == {0: 80, 1: 96, 2: 144}
    # Reproduce the four B983 computed labels, not four independent observations.
    examples = [("家人", False, "体生用", "贲", 5), ("升", True, "体克用", "师", 3),
                ("乾", False, "体克用", "小畜", 4), ("损", False, "用克体", "睽", 4)]
    for end, low, rel, source, pos in examples:
        assert recover[end, low, rel] == (source, pos)
    complete = summarize(all_rows)
    ordinary = summarize([r for r in all_rows if r[0] not in ("乾", "坤")])
    assert [complete[k] for k in ("total", "unchanged", "changed", "same_direction_as_static")] == [384,64,320,48]
    assert [ordinary[k] for k in ("total", "unchanged", "changed", "same_direction_as_static")] == [372,60,312,48]
    # Each arrow is reversible on the full set. Removing two starting hexagrams breaks this.
    assert complete["counts"] == [list(col) for col in zip(*complete["counts"])]
    same_use = [r for r in all_rows if r[0] == "睽" and r[1] <= 3]
    same_end = sorted((r for r in all_rows if r[4] == "未济" and r[1] <= 3), key=lambda r: r[1])
    assert [r[4:8] for r in same_use] == [
        ("未济", "坎", "北", "体克用"), ("噬嗑", "震", "东", "体克用"),
        ("大有", "乾", "西北", "体克用")]
    assert [(r[0], r[3], r[7]) for r in same_end] == [
        ("睽", "兑", "体克用"), ("晋", "坤", "体生用"), ("鼎", "巽", "用生体")]
    assert all(r[6] == "北" and r[8] == "用克体" for r in same_end)
    return dict(order=ORDER, complete=complete, ordinary=ordinary,
                distinct_groups=[len(by_start), len(by_end)],
                known_side={"groups_with_three_relations":len(by_side), "unique_keys":len(recover)},
                unknown_side={str(k):v for k, v in sorted(Counter(map(len, either_side.values())).items())},
                preimage_sizes={str(k):v for k, v in sorted(inverse_counts.items())},
                b983_examples=examples,
                columns="本 爻 体 原用 之 变后动侧 试读方 原关系 替代关系".split(),
                same_use=same_use, same_end=same_end)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require assertions")
    print(json.dumps(check(), ensure_ascii=False, indent=None))
