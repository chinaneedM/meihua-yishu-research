"""B1291. Recover the moving line given the base hexagram and a six-trigram sum."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import json

ROOT = Path(__file__).resolve().parents[1]
M = run_path(str(ROOT / 'scripts/check-house-conditions-b1286.py'))
N = ' 乾兑离震巽坎艮坤'


def invert(word,baseline,total,lower):
    gap = total - baseline
    weight = abs(gap)
    if weight not in (4,2,1):
        return [], []
    index = (4,2,1).index(weight)
    lines = [i+1 for i in (index,index+3) if (word[i]=='1') == (gap>0)]
    return lines, [n for n in lines if n%2 == lower%2]


def compute():
    data = defaultdict(list)
    counts, lengths = Counter(), Counter()
    template = {}
    for word,t in M['base']['T'].items():
        assert N.index(t) == 8-int(word,2)
    for h,n,z,_,v in M['catalog']():
        data[h,v].append(n)
        template[h] = (M['L'][h], sum(N.index(c) for c in z[:4]+z[:2]),N.index(z[1]))
    # Generate valid casts without filtering the catalog by parity.
    inputs = set()
    inv = {s:h for h,s in M['L'].items()}
    t = {N.index(c):word for word,c in M['base']['T'].items()}
    for d in range(1,25):
        for k in range(1,13):
            u,l = (d-1)%8+1,(d+k-1)%8+1
            inputs.add((inv[t[l]+t[u]],(d+k-1)%6+1))
    assert len(inputs)==192
    examples = {}
    recovered = set()
    for h,(word,baseline,lower) in template.items():
        # The sum is positive and at most 48, include zero as a negative test.
        valid = []
        for total in range(49):
            lines,cast = invert(word,baseline,total,lower)
            assert lines == data.get((h,total),[])
            assert cast == [n for n in lines if (h,n) in inputs]
            assert len(cast)<=1
            recovered.update((h,n) for n in cast)
            if lines:
                counts[len(lines)] += 1
                valid.append([total,lines,cast])
        lengths[len(valid)] += 1
        assert len(valid)==3+sum(a!=b for a,b in zip(word[:3],word[3:]))
        if h in ('井','噬嗑','丰','益'):
            examples[h] = dict(base=baseline, options=valid)
    assert recovered==inputs
    assert counts=={1:192,2:96} and lengths=={3:8,4:24,5:24,6:8}
    return dict(by_size=dict(counts),distinct_totals=dict(lengths),n_cast=len(recovered),examples=examples)


if __name__=='__main__':
    result = json.loads(json.dumps(compute()))
    target = ROOT/'docs/HOUSE-SUM-INVERSE-B1291.json'
    if target.exists():
        assert json.loads(target.read_text(encoding='utf8'))['data']['results']==result
    print(result)
