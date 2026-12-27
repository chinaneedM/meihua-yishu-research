"""B1017. Same printed numerals on different civil days, with the hour held fixed."""
from datetime import date, timedelta
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
cast = runpy.run_path(str(HERE / "audit-season-labels-b996.py"))["cast"]


def check():
    # Transcribed dates in the Meiji 23 almanac, images 6 and 19-21.
    starts = [date(1890, m, d) for m, d in [(1, 21), (2, 19), (3, 21)]]
    terms = [date(1890, m, d) for m, d in [(2, 4), (3, 5), (4, 5)]]
    first = date(1890, 2, 11)
    second = starts[2] + timedelta(days=10)
    assert second == date(1890, 3, 31) and (second - first).days == 48
    assert starts[0] < terms[0] < first < starts[1] < terms[1] < starts[2] < second < terms[2]
    assert (first - starts[0]).days + 1 == 22
    assert [date(1890, 3, 21) + timedelta(days=i) for i in (0, 10)] == [starts[2], second]
    printed = cast(3, 2, 11, 6)
    assert (printed["upper_total"], printed["total"], printed["original"],
            printed["move"], printed["result"]) == (16, 22, "师", 4, "解")
    fits, trials = [], []
    for stamp, lunar, day in [(first, 12, 22), (second, 2, 11)]:
        term = sum(t <= stamp for t in terms)
        for label, m, d in [
            ("civil", stamp.month, stamp.day),
            ("lunar", lunar, day),
            ("term_with_civil_day", term, stamp.day),
            ("term_with_lunar_day", term, day),
        ]:
            trial = cast(3, m, d, 6)
            trials.append([stamp.isoformat(), label, trial])
            if trial == printed:
                fits.append([stamp.isoformat(), label])
    assert fits == [["1890-02-11", "civil"], ["1890-03-31", "lunar"],
                    ["1890-03-31", "term_with_lunar_day"]]
    return dict(year_hour_fixed=[3, 6], distance_days=(second - first).days,
                printed_reconstructed=printed, controls=trials, identical_inputs=fits)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
