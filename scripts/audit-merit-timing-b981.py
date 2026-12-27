"""Sensitivity of 求名 to a defined search domain. No forecasting or priority rule."""
from collections import Counter
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]


def data(batch):
    path, = (ROOT / "docs").glob(f"*-B{batch}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def compare():
    # Only for this comparison, look up three-line names as pure hexagrams.
    named = "震离兑坎乾坤巽艮"
    month = {n: m for m, r in enumerate(data(975)["normalized_by_month"], 1)
             for n in r.split()}
    boxes = {n: [] for n in named}
    for m, r in zip([11, 12, *range(1, 12)], data(972)["table"], strict=True):
        for code in r.split()[1:]:
            key = code.strip("@+-")
            if key in boxes:
                boxes[key].append([m, code])
    assert len(month) == 64
    assert [month[x] for x in named] == [10, 4, 10, 10, 4, 10, 4, 4]
    assert boxes == {"震": [[2, "@震"]], "离": [[5, "@离"]], "兑": [[8, "@兑"]],
                     "坎": [[11, "@坎"]], "乾": [[4, "乾"]], "坤": [[10, "坤"]],
                     "巽": [[7, "巽+"], [8, "巽-"]], "艮": [[9, "艮+"], [10, "艮-"]]}
    return {n: dict(boxes=boxes[n], body_month=month[n]) for n in named}


def check():
    base = runpy.run_path(str(ROOT / "scripts/audit-month-body-b973.py"))
    lookup = base["lines"]()
    trigram = dict(zip(base["TRI"], "乾兑离震巽坎艮坤", strict=True))
    element = dict(zip("乾兑离震巽坎艮坤", "金金火木木水土土", strict=True))
    feeds = {"木":"水", "火":"木", "土":"火", "金":"土", "水":"金"}
    harms = {"木":"金", "火":"水", "土":"木", "金":"火", "水":"土"}
    for x in trigram:
        assert lookup[trigram[x]] == x * 2
    totals = [Counter() for _ in range(4)]
    neither = [set() for _ in totals]
    ordinary = [Counter() for _ in totals]
    inverse = {v: k for k, v in lookup.items()}
    example = []
    for name, x in lookup.items():
        for i in range(6):
            y = x[:i] + ("1" if x[i] == "0" else "0") + x[i+1:]
            move = 0 if i < 3 else 3
            stable = 3 - move
            body = trigram[x[stable:stable+3]]
            e = element[body]
            slots = [trigram[b] for b in (x[move:move+3], x[1:4], x[2:5],
                                          y[move:move+3], y[1:4], y[2:5])]
            if name == "益":
                example.append([i+1, body, inverse[y], "".join(slots)])
            if (name, i+1) == ("乾", 6):
                assert body == "乾" and y == lookup["夬"]
                assert slots == list("乾乾乾兑乾乾")
            for k, n in enumerate((1, 3, 4, 6)):
                found = {element[z] for z in slots[:n]}
                flag = ("生" if feeds[e] in found else "无生") + ("有克" if harms[e] in found else "无克")
                active = [totals[k]]
                if name not in ("乾", "坤"):
                    active.append(ordinary[k])
                for counter in active:
                    counter[flag] += 1
                    if flag == "无生无克" and element[slots[0]] == e:
                        counter["其中本用比和"] += 1
                if flag == "无生无克":
                    neither[k].add((name, i+1))
    for group, size in ((totals, 384), (ordinary, 372)):
        for c in group:
            assert sum(c[t] for t in ("生有克", "生无克", "无生有克", "无生无克")) == size
            assert c["其中本用比和"] <= c["无生无克"]
    assert neither[0] > neither[1] > neither[2] > neither[3]
    assert {i for name, i in neither[3] if name == "益"} == {1, 5}
    assert [r[2] for r in example] == ["观", "中孚", "家人", "无妄", "颐", "屯"]
    assert [r[3] for r in example] == [
        "震坤艮坤坤艮", "震坤艮兑震艮", "震坤艮离坎离",
        "巽坤艮乾艮巽", "巽坤艮艮坤坤", "巽坤艮坎坤艮"]
    ref = data(133)["formal"]["counts"]
    assert ref["total"] == 372
    assert ref["strictBoth"] == ordinary[2]["生有克"] == 86
    assert ref["strictNeither"] == ordinary[2]["无生无克"] == 30
    return dict(all_inputs=totals, ordinary=ordinary, yi=example,
                widest_neither=[list(t) for t in sorted(neither[3])])


if __name__ == "__main__":
    snapshot = data(981)
    assert compare() == snapshot["projection"]
    assert check() == snapshot["scope_counts"]
    print("B981 PASS: 8 projections, 384/372 inputs, 4 domains, six changes of 益")
