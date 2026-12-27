"""Offline checks for B965. A printed witness and counterfactual inputs stay separate."""
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve()
LAYOUT = run_path(str(HERE.with_name("audit-household-month-b962.py")))["layout"]
AUDIT = HERE.parents[1] / "docs" / "LEAP-MONTH-AND-SEASON-COMMENTARIES-B965.json"


def compute(year, month, day, hour):
    upper = year + month + day
    total = upper + hour
    return dict(inputs=[year, month, day, hour], upper=upper, total=total,
                **LAYOUT([upper % 8 or 8, total % 8 or 8], total % 6 or 6))


def controls():
    # D12 does not label its example as an intercalary month.
    text = compute(5, 9, 6, 10)
    assert (text["upper"], text["total"]) == (20, 30)
    assert (text["primary"], text["moving"], text["changed"]) == ([4, 6], 6, [3, 6])
    # Days on either side of B252's hypothetical split. No date reconstruction.
    pairs = {}
    signatures = {}
    for model, months in (("repeat", (9, 9)), ("advance", (10, 10)),
                          ("split", (9, 10)), ("omit", (0, 0))):
        cases = [compute(5, month, day, 10) for month, day in zip(months, (15, 16))]
        pairs[model] = cases
        signatures[model] = tuple(r["primary"][0] for r in cases)
    assert len(set(signatures.values())) == len(pairs)
    for i in (0, 1):
        assert len({sig[i] for sig in signatures.values()}) < len(pairs)
    # T38: branch ordinal vs. drum count cited in margin. Never infer a clock.
    drum = [9, 8, 7, 6, 5, 4] * 2
    cases = [dict(branch=b, ordinal=t, drum=d,
                  same_lower=(t-d) % 8 == 0, same_line=(t-d) % 6 == 0)
             for t, (b, d) in enumerate(zip("子丑寅卯辰巳午未申酉戌亥", drum), 1)]
    assert [r["branch"] for r in cases if r["same_lower"]] == list("子辰未亥")
    assert [r["branch"] for r in cases if r["same_line"]] == list("丑辰未戌")
    assert [r["branch"] for r in cases if r["same_lower"] and r["same_line"]] == list("辰未")
    return dict(printed_case=text, synthetic_pairs=pairs, hour_controls=cases,
                synthetic_drum_substitution=compute(5, 9, 6, drum[9]))


if __name__ == "__main__":
    result = controls()
    if result != json.loads(AUDIT.read_text(encoding="utf-8"))["calculations"]:
        raise SystemExit("B965 calculation mismatch")
    print("B965 PASS: 1 printed example, 4 synthetic pairs, 12 hour contrasts")
