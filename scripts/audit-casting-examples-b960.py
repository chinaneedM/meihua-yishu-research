"""Check eleven arithmetic paths for ten printed examples. No divination runtime."""
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs/CASTING-EXAMPLES-AND-BOUNDARY-EVIDENCE-B960.json"
# Each string runs from bottom to top. Hexagrams are indexed upper then lower.
LINES = ("111", "110", "101", "100", "011", "010", "001", "000")
NAMES = {
    (2, 3): "革", (2, 7): "咸", (1, 5): "姤", (3, 5): "鼎",
    (5, 5): "巽", (8, 5): "升", (8, 1): "泰", (7, 8): "剝",
    (7, 7): "艮", (7, 2): "損", (5, 2): "中孚", (7, 3): "賁",
    (5, 3): "家人", (8, 6): "師", (5, 1): "小畜", (1, 1): "乾",
    (3, 2): "睽", (7, 1): "大畜", (1, 8): "否",
}


def rem(n, size):
    assert n > 0
    return (n - 1) % size + 1


def path(mode, parts):
    if mode == "calendar":
        y, m, d, h = parts
        assert all(1 <= x <= k for x, k in zip(parts, (12, 12, 30, 12)))
        upper = y + m + d
        lower = total = upper + h
    elif mode == "paired":
        upper, lower = parts
        total = upper + lower
    else:
        assert mode in ("sound_hour", "object_hour")
        upper, lower, hour = parts
        assert 1 <= hour <= 12
        total = upper + lower + hour
    u, l, moving = rem(upper, 8), rem(lower, 8), rem(total, 6)
    before = LINES[l-1] + LINES[u-1]
    i = moving - 1
    after = before[:i] + str(1 - int(before[i])) + before[i+1:]
    changed = (LINES.index(after[3:]) + 1, LINES.index(after[:3]) + 1)
    assert [j for j in range(6) if before[j] != after[j]] == [i]
    return dict(total=total, upper=u, lower=l, moving=moving,
                primary=NAMES[u, l], changed=NAMES.get(changed), changed_pair=list(changed))


def verify(rows):
    assert len(rows) == 11 and len({x["case"] for x in rows}) == 10
    assert [r["case"] for r in rows if r["mode"] == "calendar"] == ["觀梅", "牡丹"]
    for r in rows:
        out = path(r["mode"], r["parts"])
        assert out == r["recomputed"], r
        assert out["primary"] == r["named"] and out["changed"] == r["target"]
        assert out["total"] == r["sum_check"] and out["moving"] == r["line_check"]
    by = {x["key"]: x["recomputed"] for x in rows}
    assert by["knock"]["total"] - by["old"]["total"] == 6
    assert all(value == by["old"][key] for key, value in by["knock"].items() if key != "total")
    assert by["peony"]["moving"] != by["knock"]["moving"]
    assert path("paired", [7, 2])["moving"] == 3
    assert path("paired", [7, 2])["changed"] != by["plaque2"]["changed"]
    assert path("calendar", [6, 3, 16, 7])["moving"] == 2
    assert sum(x["mode"].endswith("hour") or x["mode"] == "calendar" for x in rows) == 8
    return {"examples": 10, "paths": len(rows), "date_inputs": 2,
            "same_chart_different_inputs": ["knock", "old"]}


if __name__ == "__main__":
    data = json.loads(AUDIT.read_text(encoding="utf-8"))
    print("PASS B960", verify(data["paths"]))
