"""Inspect each consecutive three-line group, bottom up. No divination engine."""
from pathlib import Path
import runpy
import json

lib = runpy.run_path(str(Path(__file__).with_name("check-zhongfu-steps-b1352.py")))
w, flip, bits = lib["windows"], lib["flip"], lib["bits"]


def check():
    assert len(set(bits.values())) == 64
    cases = [(h, n, flip(h, n)) for h in bits for n in range(1, 7)]
    assert len(cases) == 384
    controls = [[n, k, w(k)] for h, n, k in cases if h == "屯"]
    assert w("屯") == "震坤艮坎"
    assert [row for row in controls if row[2][1] == "坎"] == [[3, "既济", "离坎离坎"]]
    assert [n for n, k, z in controls if "坎" in z] == [1, 2, 3]
    # Shared lines 3 and 4 cannot simultaneously be 10 (Kan) and 00 (Gen).
    assert not any(w(h)[1:3] == "坎艮" for h in bits)
    assert not any(w(h)[:2] == "震坎" for h in bits)
    loose = sorted(h for h in bits if set("震艮坎") <= set(w(h)))
    assert len(loose) == 11
    matched = sorted([[h, n, k] for h, n, k in cases
                      if w(h)[0] == "震" and w(h)[2] == "艮" and w(k)[1] == "坎"])
    assert matched == sorted([["屯", 3, "既济"], ["益", 3, "家人"]])
    return dict(order=["123", "234", "345", "456"], before=w("屯"),
                controls=controls, loose=loose, matched=matched)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False))
