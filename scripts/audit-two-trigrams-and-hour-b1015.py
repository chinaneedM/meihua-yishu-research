"""B1015. Do not conflate the sum before timing adjustments with the moving line."""
from itertools import product
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
build = runpy.run_path(str(HERE / "audit-stroke-inputs-b992.py"))["build"]
cast = runpy.run_path(str(HERE / "audit-season-labels-b996.py"))["cast"]


def check():
    inputs = list(product(range(1, 9), range(1, 9), range(1, 13)))
    values = [sum(triple) for triple in inputs]
    assert len(inputs) == 768 and set(values) == set(range(3, 29))
    maximum = [x for x in inputs if sum(x) == max(values)]
    assert maximum == [(8, 8, 12)]
    assert all(v <= 38 for v in values) and 38 not in values
    wine = [build(6, 3, 6+3+h) for h in (6, 4)]
    assert [(x["original"], x["move"], x["result"]) for x in wine] == [
        ("既济", 3, "屯"), ("既济", 1, "蹇")]
    travel = cast(1, 1, 1, 4)
    assert travel["upper_total"] == 3 and travel["total"] == 7
    assert (travel["original"], travel["move"], travel["result"]) == ("旅", 1, "离")
    lower = [cast(1, 1, 1, h) for h in (1, 2, 3)]
    assert [ex["total"] for ex in lower] == [4, 5, 6]
    # Adding eight to a count leaves a trigram unchanged, but does it move a line?
    different = sum((sum(x)+8) % 6 != sum(x) % 6 for x in inputs)
    assert different == len(inputs)
    return dict(number_of_triples=len(inputs), raw_range=[min(values), max(values)],
                maximum=maximum, reaches_38=values.count(38), wine=wine,
                travel=travel, smaller_controls=lower, add_eight_changes_line=different)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
