"""Check B119's north readings against a complete, conditional bird-count example.

The south example alone comes from S52. The north rows and counts above eight
are controls. They are not observed cases or a selection of a forecasting rule.
"""
from collections import Counter
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
BIRD = ROOT / "docs/WIND-BIRD-SOUND-DIRECTION-B119.json"
NAMES = "乾兑离震巽坎艮坤"


def rem(n, m):
    return (n - 1) % m + 1


def check():
    roles = runpy.run_path(str(ROOT / "scripts/audit-loss-roles-b987.py"))
    triples = {(r[3], r[2], r[1]) if r[1] <= 3 else (r[2], r[3], r[1]): r
               for r in roles["enumerate_rows"]()}  # lower, upper, moving line
    assert len(triples) == 384

    def cast(count, direction, hour, raw=False):
        upper_number = rem(count, 8)
        total = (count if raw else upper_number) + direction + hour
        pos = rem(total, 6)
        r = triples[NAMES[direction-1], NAMES[upper_number-1], pos]
        return [total, r[0], pos, r[4], r[2], r[3], r[7]]

    south = cast(6, 3, 8)
    assert south == [17, "既济", 5, "明夷", "离", "坎", "用克体"]
    fourteen = [cast(14, 3, 8, raw) for raw in (False, True)]
    assert fourteen[0] == south and fourteen[1][:4] == [25, "既济", 1, "蹇"]
    for count in range(1, 25):
        for hour in range(1, 13):
            for direction in range(1, 9):
                x = cast(count, direction, hour)
                y = cast(count, direction, hour, True)
                assert x[1] == y[1]
                assert (x[2] == y[2]) == (((count - 1) // 8) % 3 == 0)
                assert (x[3] == y[3]) == (x[2] == y[2])
                assert cast(count+24, direction, hour, True)[1:] == y[1:]

    previous = json.loads(BIRD.read_text(encoding="utf-8"))["formal"]["northVariant"]["rows"]
    assert len(previous) == 96
    assert {(r["upper"], r["hour"]) for r in previous} == {
        (n, h) for n in range(1, 9) for h in range(1, 13)}
    matches, tally = [], Counter()
    for r in previous:
        n, h = r["upper"], r["hour"]
        a, b = cast(n, 6, h), cast(n, 7, h)
        assert r["kanNorth"] == {"lower": 6, "moving": a[2]}
        assert r["genNorth"] == {"lower": 7, "moving": b[2]}
        assert a[1] != b[1] and a[2] != b[2]
        assert (a[3] == b[3]) == (a[2] == 2 and b[2] == 3) == ((n+h) % 6 == 2)
        tally["same_end"] += a[3] == b[3]
        tally["same_moving_side"] += (a[2] <= 3) == (b[2] <= 3)
        tally["same_relation"] += a[6] == b[6]
        if a[3] == b[3]:
            assert a[4] == b[4] and a[6] != b[6]
            matches.append([n, h, a[3], a[6], b[6]])
    assert len(matches) == 16
    assert tally == {"same_end": 16, "same_relation": 8, "same_moving_side": 64}
    assert Counter(r[2] for r in matches) == Counter({n: 2 for n in "否萃晋豫观比剥坤"})
    assert all(r[3] != r[4] for r in matches)
    assert [cast(6, d, 8) for d in (6, 7)] == [
        [20, "坎", 2, "比", "坎", "坎", "比和"],
        [21, "蹇", 3, "比", "坎", "艮", "用克体"]]
    return dict(columns="总数 本卦 动爻 之卦 体 原用 原关系".split(), south=south,
                south_14_reduced_then_raw=fourteen, count_checks=24*12*8,
                north_6=[cast(6, d, 8) for d in (6, 7)], compared=len(previous),
                matching_counts=tally, match_columns="上数 时数 之卦 坎北原关系 艮北原关系".split(),
                pairs=matches)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require assertions")
    print(json.dumps(check(), ensure_ascii=False))
