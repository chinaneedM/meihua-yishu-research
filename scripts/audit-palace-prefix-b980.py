"""Test a palace prefix against a proposed movement, without inferring events."""
from pathlib import Path
import runpy
import json

ROOT = Path(__file__).resolve().parents[1]
# Ten explicit prefixes in K84–88, not a count of examples in the chapter.
READINGS = [
    ("84L", "震", "解"), ("85R", "坎", "屯"), ("85L", "离", "蒙"),
    ("86R", "兑", "归妹"), ("86L", "离", "同人"), ("87R", "艮", "履"),
    ("87L", "兑", "困"), ("87L", "巽", "蛊"), ("88R", "兑", "咸"),
    ("88L", "离", "未济"),
]


def verify():
    b = runpy.run_path(str(ROOT / "scripts/audit-month-body-b973.py"))
    f = b["match"]()["fills"]
    lines = b["lines"]()
    names = {x: n for n, x in lines.items()}

    def change(n, i):
        x = lines[n]
        return names[x[:i-1] + b["exchange"](x[i-1]) + x[i:]]

    def diff(a, b):
        return [i for i, (x, y) in enumerate(zip(lines[a], lines[b]), 1) if x != y]

    rows = []
    for at, prefix, name in READINGS:
        assert prefix == f[name][0]
        rows.append([at, prefix, name, f[name][1], diff(prefix, name)])
    assert len({r[2] for r in rows}) == 10
    controls = []
    for n, i, target in [("解", 5, "困"), ("困", 5, "解"), ("咸", 4, "蹇")]:
        assert diff(f[n][0], n) != [i] and change(n, i) == target
        controls.append([n, i, target])
    assert change("兑", 4) != "咸" and change("震", 5) != "解"
    assert diff("咸", "蹇") == [4] and f["解"][7] == 12
    return {"prefixes": rows, "single_changes": controls}


if __name__ == "__main__":
    data = json.loads((ROOT / "docs/PALACE-PREFIX-AND-TIMING-B980.json").read_text(encoding="utf-8"))
    assert verify() == data["results"]
    print("B980 PASS: ten palace prefixes, three explicit motion tests")
