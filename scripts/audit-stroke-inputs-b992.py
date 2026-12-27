"""Tests for the two Xilin inscription counts. Controls are hypothetical."""
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE / "audit-month-body-b973.py"))
lookup = {v: k for k, v in base["lines"]().items()}
trigrams = base["TRI"]  # bottom to top, 1 = 乾 ... 8 = 坤


def rem(value, size):
    assert value > 0 and size > 0
    return (value - 1) % size + 1


def build(upper, lower, total):
    u, l, move = rem(upper, 8), rem(lower, 8), rem(total, 6)
    bits = trigrams[l-1] + trigrams[u-1]
    end = bits[:move-1] + str(1-int(bits[move-1])) + bits[move:]
    return dict(upper=u, lower=l, total=total, move=move, original=lookup[bits],
                nuclear=lookup[bits[1:4]+bits[2:5]], result=lookup[end])


def check():
    rows = [build(x, y, x+y) for x in (7, 6) for y in (8, 10)]
    control = build(7, 10, 7+rem(10, 8))
    assert [(r['original'], r['move'], r['result']) for r in rows+[control]] == [
        ('剥', 3, '艮'), ('损', 5, '中孚'), ('比', 2, '坎'), ('节', 4, '兑'),
        ('损', 3, '大畜')]
    assert rows[0]['nuclear'] == '坤'
    assert rows[1]['nuclear'] == control['nuclear'] == '复'
    # A multiple of eight can be invisible to the line test as well.
    for q in range(1, 25):
        assert (rem(17+8*q, 6) == rem(17, 6)) == (q % 3 == 0)
    return dict(text_counts=rows[:2], alternative_counts=rows[2:],
                reduced_line_control=control)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
