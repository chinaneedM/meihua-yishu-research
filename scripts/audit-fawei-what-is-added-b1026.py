"""B1026. Conditional diagnostics only. The two physical witnesses differ."""
import json
from collections import Counter
from pathlib import Path
import runpy

b = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build, rem = b["build"], b["rem"]


def trials(a, h):
    c = a+h
    u, l = rem(a, 8), rem(c, 8)
    totals = [c, a+c, u+l]
    results = [build(a, c, n) for n in totals]
    x, y, z = [r["move"] for r in results]
    k = (a-1)//8 + (c-1)//8
    assert (x == y) == (a % 6 == 0)
    assert (y == z) == (k % 3 == 0)
    assert (x == z) == ((a-8*k) % 6 == 0)
    return results


def check():
    # All possible positive sums of year branch, month number, day number.
    sums = {y+m+d for y in range(1, 13) for m in range(1, 13) for d in range(1, 31)}
    assert sums == set(range(3, 55))
    histogram = Counter()
    for a in sorted(sums):
        for h in range(1, 13):
            rows = trials(a, h)
            histogram[len({r["move"] for r in rows})] += 1
            assert len({r["original"] for r in rows}) == 1
    assert sum(histogram.values()) == 624
    plum, peony = trials(34, 9), trials(25, 4)
    assert [r["move"] for r in plum] == [1, 5, 5]
    assert [r["move"] for r in peony] == [5, 6, 6]
    taisho = trials(29, 10)
    assert [r["move"] for r in taisho] == [3, 2, 6]
    # The four tone categories are conditional tokens, not modern pronunciations.
    words = [(i, j) for i in range(1, 5) for j in range(1, 5)]
    assert sum((i == 1) != (j == 1) for i, j in words) == 6
    return dict(total_order=["date_with_hour", "both_totals", "sum_of_trigram_indices"],
                tests_by_distinct_lines={str(k): histogram[k] for k in [1, 2, 3]},
                cross_text_controls=dict(plum=plum, peony=peony, taisho=taisho),
                ordered_tone_categories=dict(strokes=10, sounds=6))


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
