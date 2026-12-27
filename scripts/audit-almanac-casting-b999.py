"""Two printed examples. Competing inputs are controls, not more examples."""
from datetime import date
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
cast = runpy.run_path(str(HERE / "audit-season-labels-b996.py"))["cast"]


def check():
    assert (date(1890, 2, 11) - date(1890, 1, 21)).days + 1 == 22
    assert date(1890, 2, 4) < date(1890, 2, 11) < date(1890, 2, 19) < date(1890, 3, 5)
    assert date(1922, 3, 6) < date(1922, 3, 15) < date(1922, 4, 5)
    results = {}
    for stamp, y, m, d, h, expected in [
        ("1890-02-11", 3, 2, 11, 6, (16, 22, "师", 4, "解")),
        ("1922-03-15", 11, 3, 15, 10, (29, 39, "渐", 3, "观")),
    ]:
        a = cast(y, m, d, h)
        assert (a["upper_total"], a["total"], a["original"], a["move"], a["result"]) == expected
        variants = dict(term_ordinal=cast(y, m-1, d, h),
                        term_branch_index=cast(y, m+1, d, h))
        if y == 3:
            # Intercalary 12 counted as 12 is a hypothesis taken from other notes.
            variants.update(month_only=cast(y, 12, d, h),
                            month_and_day=cast(y, 12, 22, h),
                            prior_year_month_day=cast(2, 12, 22, h))
        assert all(b["upper_total"] != a["upper_total"] for b in variants.values())
        assert all(b["original"] != a["original"] for b in variants.values())
        fits = [[year, month] for year in [y-1, y] for month in range(1, 13)
                if cast(year, month, d, h)["upper_total"] == a["upper_total"]]
        assert fits == [[y-1, m+1], [y, m]]
        results[stamp] = dict(printed_inputs_recomputed=a, controls=variants,
                              fixed_day_hour_exact_sum_pairs=fits)
    return results


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
