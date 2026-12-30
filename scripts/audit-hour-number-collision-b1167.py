"""Distinguish the procedure written in a book from line-only compatibility."""
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
ORDER = '乾兑离震巽坎艮坤'
A = dict(zip(ORDER, range(1,9)))
B = dict(zip('坎坤震巽中乾兑艮离', range(1,10)))
HOURS = '子丑寅卯辰巳午未申酉戌亥'


def earlier(batch):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%batch)).read_text())


def line(n):
    return (n-1) % 6 + 1


def model(order, u, v, h, times):
    total = order[u]+order[v]+times*h
    return [total, line(total)]


def compare(cases):
    rows = []
    for c in cases:
        args = (c['upper'], c['lower'], HOURS.index(c['hour'])+1)
        row = {label+str(t):model(order,*args,t)
               for label,order in [('A',A),('B',B)] for t in range(3)}
        rows.append(row)
    return rows


def grid():
    hits = []
    totals = 0
    for u,v in product(ORDER, repeat=2):
        hset = []
        for h in range(1,13):
            a,b = model(A,u,v,h,1),model(B,u,v,h,0)
            if a[1] == b[1]:
                hset.append(h)
            totals += int(a[0] == b[0])
        offset = B[u]-A[u]+B[v]-A[v]
        assert hset == [line(offset), line(offset)+6]
        hits.append(len(hset))
    return dict(domain=len(hits)*12, congruent=sum(hits), equal_totals=totals, hours_per_pair=sorted(set(hits)))


def check(d):
    rows = d['cases']
    vals = compare(rows)
    bynum = {r['physical_page']:r['observation'] for k in [1140,1141]
             for r in earlier(k)['evidence']}
    prev = earlier(1141)['cases']
    written = [[r['total'],r['moving']] for r in rows]
    expected = [[10,4],[17,5],[21,3],[10,4],[10,4]]
    return_values = dict(
        numbers=d['maps'] == {'A':A,'B':B} and B['中'] == 5 and set(B)-set(A) == {'中'},
        case_pages=[r['page'] for r in rows] == [33,35,36,37,38],
        witnesses=all(r['name'] in bynum[r['page']] for r in rows),
        parallel=all((r['page'],r['name'],A[r['upper']],A[r['lower']],r['hour'],r['total'],r['moving']) ==
                     (q['page'],q['name'],q['upper'],q['lower'],q['hour'],q['total'],q['moving'])
                     for r,q in zip(rows[2:],prev)) and len(prev) == 3,
        operations=all(r['operands']==[A[r['upper']],A[r['lower']],HOURS.index(r['hour'])+1]
                       and sum(r['operands']) == r['total'] for r in rows),
        written=written == expected,
        normal=[r['A1'] for r in vals] == expected,
        b_no_hour=[r['B0'] for r in vals] == [[10,4],[17,5],[3,3],[10,4],[16,4]],
        lines=all(v['A1'][1] == v['B0'][1] for v in vals),
        totals=[rows[i]['page'] for i,v in enumerate(vals) if v['A1'][0] != v['B0'][0]] == [36,38],
        not_distinct=rows[0]['operands'][:2] == rows[3]['operands'][1::-1] and rows[0]['hour'] == rows[3]['hour'],
        others=all(v[k][1]!=v['A1'][1] for v in vals for k in ['A0','A2','B1','B2']),
        replay=d['outputs'] == vals,
        synthetic=grid() == d['grid'] == {'domain':768,'congruent':128,'equal_totals':30,'hours_per_pair':[2]},
        held_pair=[model(a,'乾','巽',5,t) for a,t in [(A,1),(B,0)]] == [[11,5],[10,4]],
        blind_spot=all(model(A,'乾','巽',h,0)[1] == model(A,'乾','巽',h,1)[1] for h in [6,12]),
        scope=d['page_count_by_source'] == {} and d['historical_pairing_B0'] is None)
    assert all(return_values.values()), [k for k,v in return_values.items() if not v]
    return return_values


if __name__ == '__main__':
    rec = earlier(1167)
    assert check(rec['data']) == rec['review']['checks']
    print('B1167', len(rec['review']['checks']), 'PASS')
