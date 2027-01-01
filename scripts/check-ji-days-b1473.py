"""Compare possible readings in one sexagenary cycle, without choosing a rule."""
from pathlib import Path
import json

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
DAYS = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]


def matching(group):
    return {day for day in DAYS if day[0] in group or day[1] in group}


def alternatives(stems, branches, extra):
    g, b, e = map(matching, (stems, branches, extra))
    assert not b & e
    tests = {"shared_either": g | b, "shared_joint": g & b, "extra_only": e,
             "either_plus_extra": g | b | e, "either_with_extra": (g | b) & e,
             "joint_plus_extra": (g & b) | e, "joint_with_extra": g & b & e,
             "increment": e - (g | b)}
    return {key: [d for d in DAYS if d in subset] for key, subset in tests.items()}


def run():
    assert len(set(DAYS)) == 60 and DAYS[-1] == "癸亥"
    result = {"乾": alternatives("庚辛", "申酉", "戌亥"),
              "巽": alternatives("甲乙", "寅卯", "辰巳"),
              "巽_omit_si": alternatives("甲乙", "寅卯", "辰")}
    for name, data in result.items():
        n = 1 if name == "巽_omit_si" else 2
        assert [len(z) for z in data.values()] == [20, 2, 5*n, 20+4*n, n, 2+5*n, 0, 4*n]
    assert set(result["乾"]["either_with_extra"]) == {"庚戌", "辛亥"}
    assert set(result["巽"]["either_with_extra"]) == {"甲辰", "乙巳"}
    assert set(result["巽"]["either_plus_extra"]) - set(result["巽_omit_si"]["either_plus_extra"]) == {
        "丁巳", "己巳", "辛巳", "癸巳"}
    return result


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    doc = root / "docs/ONE-DAY-OR-TWO-LISTS-IN-JI-BEN-B1473.json"
    assert run() == json.loads(doc.read_text(encoding="utf-8"))["data"]["sets"]
    print("PASS B1473: 60 stem-branch days, 3 inputs, 8 comparisons")
