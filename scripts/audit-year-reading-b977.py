"""Offline comparison of two printed month tables against three printed readings."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"


def load(name):
    return json.loads((DOC / name).read_text(encoding="utf-8"))


def project():
    alg = runpy.run_path(str(ROOT / "scripts/audit-month-body-b973.py"))
    bits = alg["lines"]()
    inverse = {value: key for key, value in bits.items()}
    body = {n: m for row, m in zip(alg["D"], alg["M"]) for n in row.split()}
    daily = {}
    for m, row in zip((*alg["M"], 11), load("SEASONAL-BOXES-AND-DAILY-TERMS-B972.json")["table"]):
        for n in row.split()[1:]:
            daily.setdefault(n.strip("@+-"), []).append(m)
    assert len(body) == 63 and len(daily) == 64

    def nuclear(x):
        return inverse[x[1:4] + x[2:5]]

    result = {}
    # Only the printed pair is input. Changed lines and both nuclear forms are derived.
    for canvas, start, end in [(69, "咸", "蹇"), (68, "革", "随"), (63, "噬嗑", "震")]:
        a, b = bits[start], bits[end]
        change, = [i for i, (left, right) in enumerate(zip(a, b), 1) if left != right]
        names = [start, end, nuclear(a), nuclear(b)]
        records = [[n, bits[n], body[n], daily[n]] for n in names]
        result[str(canvas)] = dict(changed_line=change, projections=records,
                                   distinct_names=len(set(names)),
                                   body_months=sorted({r[2] for r in records}),
                                   daily_months=sorted({m for r in records for m in r[3]}))
    assert [v["changed_line"] for v in result.values()] == [4, 3, 6]
    assert [r[0] for r in result["69"]["projections"]] == ["咸", "蹇", "姤", "未济"]
    assert result["69"]["body_months"] == [1, 5, 7, 8]
    assert result["69"]["daily_months"] == [5, 10, 11]
    assert all(6 not in result[n][k] for n in ("69", "68") for k in ("body_months", "daily_months"))
    assert [r[2] for r in result["68"]["projections"]] == [2, 7, 5, 1]
    assert result["63"]["projections"][2:] == [["蹇", bits["蹇"], 8, [11]]] * 2
    return result


if __name__ == "__main__":
    assert project() == load("YEAR-READING-AND-MONTH-ROLES-B977.json")["projections"]
    print("B977 PASS: three pairs, two tables, no direct June, duplicate nuclear forms identified")
