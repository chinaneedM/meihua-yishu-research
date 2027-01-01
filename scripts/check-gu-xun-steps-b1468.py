"""Read the lines from bottom to top. Distinguish steps from positions."""
from pathlib import Path
import json
import runpy

base = Path(__file__).resolve().parents[1]
lib = runpy.run_path(str(base / "scripts/check-zhongfu-steps-b1352.py"))
flip, windows, bits = (lib[x] for x in ("flip", "windows", "bits"))


def follow(start, positions):
    state = start
    out = [start]
    for i in positions:
        state = flip(state, i)
        out.append(state)
    return out


def run():
    order = range(1, 7)
    gu, xun = [follow(h, order) for h in "蛊巽"]
    assert gu == ["蛊", "大畜", "贲", "颐", "噬嗑", "无妄", "随"]
    assert xun == ["巽", "小畜", "家人", "益", "无妄", "噬嗑", "震"]
    assert [windows(gu[i])[j] for i, j in [(1,0),(2,0),(4,3),(5,3)]] == list("乾离离乾")
    assert [windows(xun[i])[j] for i, j in [(2,0),(3,0),(5,3),(6,3)]] == list("离震离震")
    assert all(flip(u, 5) == v for u, v in zip(gu, xun))
    assert gu[4:6] == xun[5:3:-1]
    data = {}
    for row in [gu, xun]:
        start = row[0]
        one = [flip(start, i) for i in order]
        assert not set(row[2:]) & set(one)
        data[start] = dict(successive=row, single=one,
                           bits=[bits[h] for h in row],
                           windows=[windows(h) for h in row])
    assert data["巽"]["single"][4] == "蛊"
    return data


if __name__ == "__main__":
    audit = base / "docs/GU-XUN-THREE-DAYS-AND-LINE-STEPS-B1468.json"
    assert run() == json.loads(audit.read_text(encoding="utf-8"))["data"]["paths"]
    print("PASS B1468: two paths, twelve single changes, fifth-line pairing")
