"""B1290. Test four different relations to the body using ordinary mutual trigrams."""
from pathlib import Path
from runpy import run_path
from collections import Counter
import json

ROOT = Path(__file__).resolve().parents[1]
base = run_path(str(ROOT / 'scripts/check-house-conditions-b1286.py'))
ORDER = '木火土金水'
ELEMENT = dict(zip('乾兑离震巽坎艮坤','金金火木木水土土'))
NUMBER = ' 乾兑离震巽坎艮坤'


def remainder(s,n):
    return (s-1)%n+1


def compute():
    inputs = {}
    for date in range(1,25):
        for hour in range(1,13):
            u = date + 6
            v = u + hour
            inputs.setdefault((remainder(u,8),remainder(v,8),remainder(v,6)),[]).append([date,hour])
    assert len(inputs) == 192
    tally, rows = Counter(), []
    for h,n,z,body,total in base['catalog']():
        static = int(n>3)
        changed = 4 + int(n<=3)
        positions = (static,1-static,2,3,changed)
        slots = ''.join(z[i] for i in positions)
        phases = ''.join(ELEMENT[t] for t in slots)
        assert slots[0] == body and set(phases) == set(map(ELEMENT.get,z))
        rel = [(ORDER.index(t)-ORDER.index(phases[0]))%5 for t in phases]
        # The generator is one step behind, the controller two steps behind.
        a,b = 4 in rel, 3 in rel
        c,d = b and 1 in rel, a and 2 in rel
        flags = ''.join(str(int(k)) for k in [a,b,c,d])
        tally[flags] += 1
        assert (flags == '1111') == (len(set(phases)) == 5)
        key = (NUMBER.index(z[0]), NUMBER.index(z[1]), n)
        valid = inputs.get(key,[])
        assert bool(valid) == (key[1] % 2 == n % 2)
        if flags == '1111':
            rows.append(dict(name=h,line=n,six=z,slots=slots,phases=phases,
                             roles=[slots[rel.index(i)] for i in [4,3,1,2]],
                             total=total,date_hour_plus_six=valid))
    assert sum(tally.values()) == 384
    assert len(rows) == 10 and sum(bool(r['date_hour_plus_six']) for r in rows)==5
    assert [(r['name'],r['line']) for r in rows if r['phases'][0]=='木'
            and r['date_hour_plus_six']] == [('井',5)]
    return dict(tally=tally,rows=rows)


if __name__=='__main__':
    data = compute()
    f = ROOT / 'docs/FOUR-RELATIONS-AND-FIVE-PHASES-B1290.json'
    if f.exists():
        assert json.loads(f.read_text(encoding='utf8'))['data']['computed'] == data
    print(data['tally'])
    for row in data['rows']:
        print(row['name'],row['line'],row['slots'],row['roles'],row['date_hour_plus_six'])
