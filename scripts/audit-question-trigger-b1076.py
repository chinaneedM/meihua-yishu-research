"""Recompute the five historical formulas; never infer a clock convention from a chart."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "docs/QUESTION-TRIGGER-AND-TIME-INPUT-B1076.json").read_text(encoding="utf-8"))
BITS = {1: 7, 2: 3, 3: 5, 4: 1, 5: 6, 6: 2, 7: 4, 8: 0}
NUMS = {v: k for k, v in BITS.items()}


def residue(n, m):
    return (n - 1) % m + 1


def cast(mode, parts):
    if mode == "date":
        u, l = residue(sum(parts[:-1]), 8), residue(sum(parts), 8)
    else:
        u, l = residue(parts[0], 8), residue(parts[1], 8)
    total = sum(parts)
    line = residue(total, 6)
    changed = ((BITS[u] << 3) | BITS[l]) ^ (1 << (line - 1))
    return [u, l, line, NUMS[changed >> 3], NUMS[changed & 7], total]


def main():
    assert A["batch"] == "B1076"
    assert len(A["views"]) == 10
    assert len({(v["witness"], v["pdf_page"]) for v in A["views"]}) == 10
    assert all(v["zero_based"] == v["pdf_page"] - 1 for v in A["views"])
    assert all(v["status"] == "reopened_existing_page" for v in A["views"])
    assert A["japanese"]["status"] == "blocked_new_image_review"
    assert A["ledger"]["new_page_coverage"] == A["ledger"]["new_predictive_validation"] == 0
    assert not A["ledger"]["production_software_changed"]
    assert len(A["cases"]) == 5
    hours = range(1, 13)
    evaluations = 0
    for row in A["cases"]:
        mode, parts = row["mode"], row["input"]
        original = cast(mode, parts)
        assert original == row["expected"], row["id"]
        if mode == "speech":
            assert [sum(g) for g in row["tone_parts"]] == parts
            assert row["reported_time"] is None
            trial = {h: cast(mode, parts + [h]) for h in hours}
            assert [h for h, c in trial.items() if c[:5] == original[:5]] == row["artificial_hour_chart_matches"]
            assert all(c[5] != original[5] for c in trial.values())
        else:
            trial = {h: cast(mode, parts[:-1] + [h]) for h in hours}
            assert [h for h, c in trial.items() if c[2] == original[2]] == row["hour_line_matches"]
            assert [h for h, c in trial.items() if c[:5] == original[:5]] == row["hour_full_chart_matches"]
            assert len(row["hour_line_matches"]) == 2
            assert parts[-1] in row["hour_full_chart_matches"]
            if mode == "date":
                assert len(row["hour_full_chart_matches"]) == 1
            else:
                assert row["hour_line_matches"] == row["hour_full_chart_matches"]
        evaluations += len(trial)
    assert evaluations == 60
    print("B1076 PASS: five formulas, 60 hour counterfactuals, ten old page rechecks; Japanese images blocked")


if __name__ == "__main__":
    main()
