"""B1008. Compare explicit addends with the terms in the NAOJ Genroku 9 tables."""
from datetime import date, timedelta
from pathlib import Path
import json
import runpy

cast = runpy.run_path(str(Path(__file__).with_name("audit-season-labels-b996.py")))["cast"]
# First days from calendar months, term dates from the separate term view.
FIRST = ("1696-02-03", "1696-03-04", "1696-04-02", "1696-05-01", "1696-05-31",
         "1696-06-29", "1696-07-29", "1696-08-28", "1696-09-26", "1696-10-26",
         "1696-11-25", "1696-12-24")
TERMS = ("1696-02-05", "1696-03-06", "1696-04-06", "1696-05-06", "1696-06-05",
         "1696-07-06", "1696-08-05", "1696-09-05", "1696-10-05", "1696-11-05",
         "1696-12-05", "1697-01-05")


def check():
    first = list(map(date.fromisoformat, FIRST))
    terms = list(map(date.fromisoformat, TERMS))
    assert all((b-a).days in (29, 30) for a, b in zip(first, first[1:]))
    before = [(b-a).days for a, b in zip(first, terms)]
    assert before == [2, 2, 4, 5, 5, 7, 7, 8, 9, 10, 10, 12]
    examples = []
    for m, hour, printed, name in [(3, 7, (14, 21), "井"), (5, 9, (16, 25), "泰")]:
        day = first[m-1] + timedelta(days=9)
        n = (day-terms[m-1]).days + 1
        assert n > 1
        a, b = cast(1, m, 10, hour), cast(1, m, n, hour)
        assert (a["upper_total"], a["total"]) == printed
        assert a["original"] == name and b["original"] != name
        assert printed[0] - 1 - m == 10 and printed[1] - printed[0] == hour
        examples.append(dict(month=m, date=str(day), term=TERMS[m-1],
                             ordinary=a, reset_day_control=b, printed_move=(m == 3)))
    # Exclude first month (possible change of year) and every day of entry.
    count = 0
    for m in range(2, 13):
        for d in range(1, before[m-1]+1):
            for h in range(1, 13):
                a, b = cast(1, m, d, h), cast(1, m-1, d, h)
                assert all(a[k] != b[k] for k in ("upper", "lower", "move", "original"))
                count += 1
    assert sum(before[1:]) == 79 and count == 948
    return dict(examples=examples, days_before_term=before, eligible_dates=count//12,
                hypothetical_hour_comparisons=count,
                third_month_day_four_control=[cast(1, m, 4, 7) for m in (3, 2)])


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
