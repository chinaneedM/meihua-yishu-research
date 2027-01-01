"""Check the Yi 3/4/5 glosses with adjacent triples and independent bit masks."""
from itertools import combinations
from pathlib import Path
import json
import runpy

lib = runpy.run_path(str(Path(__file__).with_name("check-zhongfu-steps-b1352.py")))
bits, flip, swap = lib["bits"], lib["flip"], lib["swap"]
names = {int(b, 2): h for h, b in bits.items()}


def centers(h):
    b = bits[h]
    return [i + 1 for i in range(1, 5) if b[i-1:i+2] == "010"]


def check():
    assert len(names) == 64
    assert {h for h in bits if len(centers(h)) == 2} == {"既济", "未济", "解", "蹇", "坎"}
    single = []
    pairs = []
    for i in range(1, 7):
        k = flip("益", i)
        single.append([i, k, centers(k)])
    for i, j in combinations(range(1, 7), 2):
        k = names[int(bits["益"], 2) ^ (1 << (6-i)) ^ (1 << (6-j))]
        assert k == flip(flip("益", j), i)
        if bits["益"][i-1] != bits["益"][j-1]:
            assert k == swap("益", i, j)
        pairs.append([i, j, k, centers(k)])
    assert not any(len(x[-1]) == 2 for x in single)
    assert [x for x in pairs if len(x[-1]) == 2] == [[3, 6, "既济", [3, 5]]]
    assert single[2] == [3, "家人", [3]] and single[5] == [6, "屯", [5]]
    assert bits["既济"][2:5] == "101"  # Li if 3–5 is taken as one span
    assert flip("屯", 3) == flip("家人", 6) == "既济"
    return dict(single=single, pairs=pairs, shared_end="既济", centers=centers("既济"))


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False))
