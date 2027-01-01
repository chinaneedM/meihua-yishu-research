"""Audit the line changes separately from the historical interpretation."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
base = runpy.run_path(str(ROOT / "scripts/check-qian-static-b1282.py"))
L = base["L"]
H = {w: h for h, w in L.items()}
assert len(H) == 64


def slots(h):
    return base["trace"](L[h], 0)[0][:4]


def flip(h, *positions):
    assert set(positions) <= set(range(1, 7))
    return H["".join(str(int(c) ^ int(n in positions)) for n, c in enumerate(L[h], 1))]


def difference(h, k):
    return [i for i, (x, y) in enumerate(zip(L[h], L[k]), 1) if x != y]


def check():
    assert flip("需", 6) == "小畜"
    assert flip("小畜", *range(1, 7)) == "豫"
    assert slots("豫") == "震坤坎艮" and slots("小畜") == "巽乾离兑"
    assert flip("豫", 1, 4) == "复" and L["豫"].count("1") == 1
    assert flip("小畜", 4) == "乾"
    assert slots("涣") == "巽坎艮震" and slots("观") == "巽坤艮坤"
    assert flip("涣", 2) == "观" and flip("涣", 6) == "坎"
    cases = [("需", "小畜"), ("豫", "小畜"), ("豫", "复"), ("小畜", "乾"),
             ("涣", "观"), ("涣", "坎")]
    return [[h, L[h], slots(h), k, L[k], slots(k), difference(h, k)] for h, k in cases]


if __name__ == "__main__":
    print("B1326 PASS", len(check()))
