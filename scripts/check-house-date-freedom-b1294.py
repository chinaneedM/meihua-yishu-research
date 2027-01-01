"""B1294. Assign only the six residues forced by the three changed hexagrams."""
from itertools import permutations, product
from pathlib import Path
from runpy import run_path
import json

ROOT=Path(__file__).resolve().parents[1]
M=run_path(str(ROOT/'scripts/check-three-houses-recast-b1293.py'))
ORDER, SHAPE, T = [M[k] for k in ('ORDER','SHAPE','T')]


def candidate_rows(d,w,k):
    fixed = {}
    rows = []
    for stroke,goal in zip((6,4,k),('坤巽','震震','巽兑')):
        upper = d+stroke
        lower = upper+w
        line = (lower-1)%6+1
        z = SHAPE[goal[1]]+SHAPE[goal[0]]
        base = z[:line-1]+str(1-int(z[line-1]))+z[line:]
        slots = M['ordinary'](base,line)
        assert slots[4:]==goal
        for symbol,val in zip(slots[:2],(upper,lower)):
            num = (val-1)%8+1
            if fixed.setdefault(symbol,num)!=num or len(set(fixed.values()))!=len(fixed):
                return
        rows.append((line,slots))
    missing=[c for c in ORDER if c not in fixed]
    for vals in permutations(sorted(set(range(1,9))-set(fixed.values()))):
        table={**fixed,**dict(zip(missing,vals))}
        totals = [sum(table[t] for t in s) for _,s in rows]
        yield dict(d=d,w=w,code=''.join(str(table[t]) for t in ORDER),rows=rows,totals=totals)


def compute():
    results = {}
    for k in (21,31):
        records = [r for d,w in product(range(1,25),range(1,13)) for r in candidate_rows(d,w,k)]
        def summary(group):
            def count(s):
                return [len(s),len({r['code'] for r in s}),len({(r['d'],r['w']) for r in s})]
            return {key:count([r for r in group if f(r)]) for key,f in [
                ('fixed',lambda r:r['d']==16 and r['w']==7),
                ('fixedDate',lambda r:r['d']==16),
                ('fixedHour',lambda r:r['w']==7),
                ('free',lambda r:True)]}
        branch = {'changed':summary(records)}
        for year in (22,27):
            group = [r for r in records if r['totals']==[29,year,31]]
            branch[str(year)]=dict(summary=summary(group),hits=group)
        results[str(k)] = branch
    return results


if __name__=='__main__':
    out = json.loads(json.dumps(compute()))
    f = ROOT/'docs/HOUSE-DATE-FREEDOM-B1294.json'
    if f.exists():
        assert json.loads(f.read_text(encoding='utf8'))['data']['solved']==out
    for k,branch in out.items():
        print(k,branch['changed'])
        for y in ('22','27'):
            print(y,branch[y]['summary'],branch[y]['hits'][:2])
