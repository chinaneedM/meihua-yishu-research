"""B1286. Compare two conditional clauses with ordinary single-line changes."""
from pathlib import Path
import json
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]
base = run_path(str(ROOT / 'scripts/check-qian-static-b1282.py'))
L = base['L']


def catalog():
    for h, word in L.items():
        for n in range(1, 7):
            z, _, body = base['trace'](word, n - 1)
            total = sum(' 乾兑离震巽坎艮坤'.index(t) for t in z)
            yield (h, n, z, body, total)


def compute():
    all_rows = list(catalog())
    assert len(all_rows) == 384
    result = {}
    for h, n, y in [('井', 5, 29), ('益', 2, 31)]:
        src, = [r for r in all_rows if r[:2] == (h,n)]
        assert src[3:] == ("巽", y) and src[2].count("兑") == 1
        assert ("坎" in src[2]) == (h == "井")
        s = {}
        for key, test in [
            ('noDui', lambda z: '兑' not in z),
            ('noMutualDui', lambda z: '兑' not in z[2:4]),
            ('oneKan', lambda z: z.count('坎') == 1),
            ('oneKanWithDui', lambda z: z.count('坎') == 1 and '兑' in z),
            ('oneKanWithoutDui', lambda z: z.count('坎') == 1 and '兑' not in z)
        ]:
            if (h == '井' and key.startswith('one')) or (h == '益' and key=='noMutualDui'):
                continue
            rows = [r for r in all_rows if test(r[2])]
            same = [r for r in rows if r[0] == h]
            by = [r for r in rows if r[3:] == ('巽', y)]
            s[key] = dict(
                original=[r for r in same if r[1]==n],
                sameHex=same, sameHexYear=[r for r in same if r[4]==y],
                sameBodyYear=by, sameBodyYearLine=[r for r in by if r[1]==n],
                sameYear=sum(r[4]==y for r in rows))
        result[h] = s
    return result


if __name__ == '__main__':
    d = compute()
    f = ROOT / 'docs/HOUSE-CONDITIONALS-AND-FIXED-YEARS-B1286.json'
    if f.exists():
        assert json.loads(f.read_text(encoding='utf8'))['data']['rows'] == json.loads(json.dumps(d))
    for h, cases in d.items():
        for k, v in cases.items():
            print(h, k, [(r[1], r[4]) for r in v['sameHex']], v['sameBodyYear'],v['sameYear'])
