"""Compare weighted sums with trigram multisets when the changed diagram is known."""
from collections import defaultdict, Counter
from pathlib import Path
import runpy

model = runpy.run_path(str(Path(__file__).with_name("check-matched-positions-b1331.py")))
L = model["L"]
slots = model["src"]["base"]["T"]
weight = [sum((4, 2, 1)[j-k] for k in range(4) if k <= j <= k+2) for j in range(6)]


def summary():
    assert weight == [4,6,7,7,3,1]
    catalog = list(model["src"]["catalog"]())
    assert len(catalog) == 384
    bins = defaultdict(list)
    for h,n,z,t,v in catalog:
        target = L[h][:n-1] + str(1-int(L[h][n-1])) + L[h][n:]
        start = "".join(slots[target[k:k+3]] for k in [3,0,2,1,3,0])
        total = sum(" 乾兑离震巽坎艮坤".index(k) for k in start)
        assert v == total + weight[n-1]*(2*int(target[n-1])-1)
        bins[(target,v)].append((h,n,z,t))
    assert Counter(map(len,bins.values())) == {1:320,2:32}
    hits = []
    for (target,v), group in bins.items():
        if len(group) == 1:
            continue
        (h,n,z,t),(k,m,y,u) = sorted(group, key=lambda row:row[1])
        assert (n,m) == (3,4) and target[2] == target[3]
        same_set = sorted(z) == sorted(y)
        assert same_set == (target == target[::-1])
        assert (t == u) == (target[:3] == target[3:])
        assert (t != u or same_set)
        hits.append([model["names"][target],target,v,[h,n],[k,m],same_set,t==u])
    assert sum(v[-2] for v in hits) == 8
    assert sum(v[-1] for v in hits) == 4
    return sorted(hits)


if __name__ == "__main__":
    print("B1335 PASS", len(summary()), "ambiguous target/sum pairs")
