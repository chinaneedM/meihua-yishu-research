"""Time labels and printed arithmetic only. No conversion into modern clock times."""
from pathlib import Path
import json
import runpy

ops = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build = ops["build"]
branches = "子丑寅卯辰巳午未申酉戌亥"
drums = [9, 8, 7, 6, 5, 4] * 2
# title, branch, subtotal before adding time, printed total
cases = [
    ("观梅", "申", 34, 43), ("牡丹", "卯", 25, 29), ("叩门", "酉", 6, 16),
    ("老人", "卯", 6, 10), ("少年", "午", 10, 17), ("牛", "午", 14, 21),
    ("鸡", "卯", 6, 10), ("南来少女", "未", 5, 13), ("枯枝", "辰", 5, 10),
]


def check():
    rows = []
    for title, branch, base, printed in cases:
        i = branches.index(branch)
        assert base + i + 1 == printed
        rows.append(dict(title=title, branch=branch, base=base, printed=printed,
                         ordinal=i+1, drum=drums[i], drum_control=base+drums[i]))
    ties = [r["title"] for r in rows if r["printed"] == r["drum_control"]]
    assert ties == ["南来少女", "枯枝"]
    # Compare all positive labels under the text's arithmetic, not a historical almanac.
    minima = {}
    for key, hours in [("ordinal", range(1, 13)), ("drum", drums)]:
        values = [1+1+1+h for h in hours]
        minima[key] = dict(minimum=min(values), branches=[b for b, v in zip(branches, values)
                             if v == min(values)], si=values[5])
    assert minima["drum"]["minimum"] == 7 and minima["ordinal"]["minimum"] == 4
    other = {str(h): build(2, 7, 2+7+h) for h in (4, 6)}
    assert (other["6"]["move"], other["6"]["result"]) == (3, "萃")
    assert (other["4"]["move"], other["4"]["result"]) == (1, "革")
    return dict(minima=minima, annotated_cases=rows, non_discriminating=ties, girl=other)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
