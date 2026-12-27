"""Reconcile S123–125 with the S27 branches under explicit alternative readings."""
from collections import Counter
from pathlib import Path
import runpy
import json

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
# S26–27. Bottom through top, first three for the lower trigram and last
# three for the upper trigram. Positions here and below are one-based.
NA = ("子寅辰午申戌", "巳卯丑亥酉未", "卯丑亥酉未巳", "子寅辰午申戌",
      "丑亥酉未巳卯", "寅辰午申戌子", "辰午申戌子寅", "未巳卯丑亥酉")
MONTHS = "寅卯辰巳午未申酉戌亥子丑"


def load(name):
    return json.loads((DOC / name).read_text(encoding="utf-8"))


def compare():
    b = runpy.run_path(str(ROOT / "scripts/audit-month-body-b973.py"))
    figs = b["match"]()["fills"]
    na = dict(zip(b["TRI"], NA))
    for s in NA:
        assert len(set(s)) == 6
    k = load("DUANYI-MONTH-TABLE-AND-GLYPHS-B975.json")["normalized_by_month"]
    main = {n: m for m, row in enumerate(k, 1) for n in row.split()}
    assert len(main) == 64 and all(main[n] == v[7] for n, v in figs.items())
    u = load("SEASONAL-BOXES-AND-DAILY-TERMS-B972.json")["table"]
    rows = {}
    for n, (_, _, x, _, p, _, _, m, _) in figs.items():
        s = na[x[:3]][:3] + na[x[3:]][3:]
        rows[n] = dict(branches=s, shi=p, shi_branch=s[p-1], body_month=m,
                       body_hits=[i for i, c in enumerate(s, 1) if c == MONTHS[m-1]], daily=[])
    for m, row in zip((*b["M"], 11), u):
        for token in row.split()[1:]:
            n = token.strip("@+-")
            scope = token.replace(n, "")
            s = rows[n]["branches"]
            hits = [i for i, c in enumerate(s, 1) if c == MONTHS[m-1]]
            # A stricter alternative, not supplied as the author's resolution.
            allowed = {"+": (1, 2, 3), "-": (4, 5, 6)}.get(scope, range(1, 7))
            rows[n]["daily"].append([m, scope, hits, [i for i in hits if i in allowed]])

    assert len(rows) == 64 and sum(len(r["daily"]) for r in rows.values()) == 76
    assert all(1 <= len(r["daily"]) <= 2 for r in rows.values())
    assert all([a[1] for a in r["daily"]] == ["+", "-"] for r in rows.values() if len(r["daily"]) == 2)
    assert {n for n, r in rows.items() if r["shi"] in r["body_hits"]} == {"小畜", "离", "复"}
    assert {n: r["body_hits"] for n, r in rows.items() if len(r["body_hits"]) == 2} == {
        "升": [3, 6], "临": [3, 4], "萃": [1, 6]}
    assert rows["豫"]["body_hits"] == [4] and rows["屯"]["body_hits"] == rows["小过"]["body_hits"] == []

    def histogram(items):
        hist = Counter(len(h) for h in items)
        return [hist[i] for i in range(3)]

    counts = {"body": histogram(r["body_hits"] for r in rows.values())}
    for j, name in [(2, "all_six"), (3, "restricted_half")]:
        for symbol, group in [("", "whole"), ("@", "boxed"), ("+-", "split")]:
            counts[name+"_"+group] = histogram(a[j] for r in rows.values() for a in r["daily"]
                                               if (a[1] in ("+", "-") if symbol == "+-" else a[1] == symbol))
        counts[name+"_by_name"] = histogram({i for a in r["daily"] for i in a[j]} for r in rows.values())
        assert sum(counts[name+"_by_name"]) == 64
    assert counts["body"] == [33, 28, 3]
    assert all(sum(counts["all_six_"+g]) == c for g, c in zip(("whole", "boxed", "split"), (48, 4, 24)))
    return dict(counts=counts, rows=rows)


if __name__ == "__main__":
    assert compare() == load("BRANCH-ON-LINES-AND-NEXT-CHAPTER-B978.json")["comparison"]
    print("B978 PASS: 64 names, 76 placements including 4 frames, both readings")
