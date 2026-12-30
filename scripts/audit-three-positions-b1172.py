"""Link the three calculation positions to the two named cases without supplying illegible text."""
from pathlib import Path
import json
import runpy
from itertools import product


ROOT = Path(__file__).resolve().parents[1]
TRI = runpy.run_path(str(ROOT/'scripts/audit-peony-wind-b1164.py'))['TRI']
ORDER = list(TRI)
REVERSE = {v:k for k,v in TRI.items()}


def earlier(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def mod(n, divisor):
    return (n-1) % divisor + 1


def positions(total,hour,mult=(0,1,1)):
    return [mod(total+m*hour,b) for m,b in zip(mult,(8,8,6))]


def compute(case):
    year,month,day,hour = case['values']
    a = year+month+day
    u,v,j = positions(a,hour)
    top,bottom = ORDER[u-1], ORDER[v-1]
    bits = list(TRI[bottom]+TRI[top])
    mutual = REVERSE[tuple(bits[2:5])]+REVERSE[tuple(bits[1:4])]
    bits[j-1] ^= 1
    changed = REVERSE[tuple(bits[3:])]+REVERSE[tuple(bits[:3])]
    return dict(totals=[a,a+hour,a+hour],indices=[u,v,j],
                base=top+bottom,body=top if j<=3 else bottom,use=bottom if j<=3 else top,
                changed=changed,mutual=mutual,reduced_line=mod(u+hour,6))


def models(cases):
    domain = list(product(range(8),range(8),range(6)))
    masks = []
    for r in cases:
        y,m,d,h = r['values']
        masks.append([k for k in domain if positions(y+m+d,h,k) == r['observed']])
    common = sorted(set(masks[0]).intersection(masks[1]))
    return dict(canonical=len(domain),individual=[len(v) for v in masks],
                joint=[list(t) for t in common],
                by_slot=[[[n for n in sorted({x[i] for x in v})] for i in range(3)] for v in masks])


def check(d):
    cases = d['cases']
    r,s = map(compute,cases)
    z = models(cases)
    past = earlier(1164)['data']['peony']
    pages = earlier(1165)['data']['evidence']
    result = dict(
        locators=[p['physical_page'] for p in pages if p['physical_page'] in d['pages']] == [83,84,85,86],
        branches=[k['values'] for k in cases] == [[5,12,17,9],[6,3,16,4]],
        read=[r['indices'],s['indices']] == [k['observed'] for k in cases] == [[2,3,1],[1,5,5]],
        stored=[r,s] == d['computed'],
        before=r['totals'] == [34,43,43] and s['totals'] == [25,29,29],
        act=(r['body'],r['use'],s['body'],s['use']) == ('兑','离','巽','乾'),
        changes=(r['base'],r['changed'],s['base'],s['changed']) == ('兑离','兑艮','乾巽','离巽'),
        mutual=(r['mutual'],s['mutual']) == ('乾巽','乾乾'),
        anchor=s['totals'][0:2] == [past['sum_before'],past['sum_after']] and
               s['indices'][2] == past['line'] and list(s['changed']) == past['changed'],
        early_reduction=r['reduced_line'] == s['reduced_line'] == 5 and
                        (34-2)%6 != 0 and (25-1)%6 == 0,
        models=z == d['models'] and z['canonical'] == 384 and z['individual'] == [3,32],
        common=z['joint'] == [[0,1,1]],
        ranges=z['by_slot'] == [[[0],[1],[1,3,5]],[[0,2,4,6],[1,3,5,7],[1,4]]],
        limits=d['signed_author'] is None and d['page_count_by_source'] == {})
    assert all(result.values()), [k for k,v in result.items() if not v]
    return result


if __name__ == '__main__':
    rec = earlier(1172)
    assert check(rec['data']) == rec['review']['checks']
    print('B1172', len(rec['review']['checks']), 'PASS')
