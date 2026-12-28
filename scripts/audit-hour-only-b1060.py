"""Check which alternative a recorded cast can actually distinguish."""
from itertools import combinations, product
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'


def load(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    d = load('HOUR-ONLY-AND-HOUR-NAMES-B1060.json')
    old = load('SI-HOUR-AND-SEVEN-MINIMUM-B1004.json')
    t = load('SI-HOUR-AND-JIE-B1058.json')
    labels = load('ENGISHIKI-AND-HOUR-NAMES-B1059.json')['rows']
    src = load('LEAP-MONTH-AND-SEASON-COMMENTARIES-B965.json')['witnesses']['D']
    ops = runpy.run_path(str(HERE / 'audit-stroke-inputs-b992.py'))
    checks = 0

    def check(ok, message):
        nonlocal checks
        if not ok:
            raise ValueError(message)
        checks += 1

    D,E = (d['witnesses'][k] for k in 'DE')
    for n in ('12','15','16'):
        check(D['images'][n] == src['images'][n], n)
    check(D['images']['22'] == old['witnesses']['d']['images']['22'], 22)
    check(E['sha256'] == old['witnesses']['E']['sha256'], 'Waseda')
    check(E['viewed'] == [12,15,16,22,38,39] and d['new_views'] == ['E15','E16'], 'views')
    layers = d['layers']
    check(layers[0]['values'] == [5,9,6,10] and layers[0]['final'] == ['解',6,'未济'], '12')
    check(layers[1]['line_rule'] is None, 'do not invent a formula')
    check(len(layers[3]['methods']) == 3 and layers[3]['adoption'] is None, 'three suggestions')
    check(layers[2]['kind'] == layers[4]['kind'] == 'criticism', 'voice')
    check(layers[5]['values'] == [2,7,6] and layers[5]['kind'] == 'illustration', '22')
    check(d['model']['samples'] == {'D12':[20,10],'T22':[22,6]}, 'data')
    keys = ['sum_order','only_order','sum_name','only_name']

    def fingerprint(s,h,key):
        n = labels[h-1]['ordinal' if key.endswith('order') else 'unit']
        l = s+n if key.startswith('sum') else n
        return (s%8 or 8,l%8 or 8,(s+n)%6 or 6)

    for case,(s,h) in d['model']['samples'].items():
        for k in keys:
            v = d['cases'][case][k]
            n = h if k.endswith('order') else (9,8,7,6,5,4)[(h-1)%6]
            l = s+n if k.startswith('sum') else n
            check(v == dict(addend=n,lower_operand=l,**ops['build'](s,l,s+n)), (case,k))
            check((v['upper'],v['lower'],v['move']) == fingerprint(s,h,k), (case,k))
    for k,prior in [('sum_order','order'),('sum_name','four')]:
        check(all(d['cases']['T22'][k][a] == b for a,b in t['casts'][prior].items()
                  if a!='hour'), 'same baseline')
    for case,expected in [('D12',[('解',6,'未济'),('归妹',6,'睽'),('归妹',2,'震'),('解',2,'豫')]),
                          ('T22',[('屯',4,'随'),('坎',4,'困'),('节',2,'屯'),('屯',2,'节')])]:
        check([(x['original'],x['move'],x['result']) for x in
               (d['cases'][case][k] for k in keys)] == expected, case)
    check(d['illustration']['printed'] == old['calculation']['girl']['6'], 'girl')
    check(d['illustration']['alternate'] == old['calculation']['girl']['4'], 'control')
    check(d['model']['period'] == 24 and d['model']['size'] == 288, 'domain')
    counts = {pair:[0,0] for pair in combinations(keys,2)}
    for s,h in product(range(1,25),range(1,13)):
        cells = {key:fingerprint(s,h,key) for key in keys}
        check(all(v == fingerprint(s+24,h,k) for k,v in cells.items()), (s,h))
        check((cells['sum_order'] == cells['only_order']) == (s%8 == 0), 'only when upper Kun')
        for (left,right),tot in counts.items():
            a,b = cells[left],cells[right]
            tot[0] += int(a[:2] == b[:2])
            tot[1] += int(a == b)
        plus = s+h+1
        nxt = s+(h%12+1)
        check((plus%8 == nxt%8) == (h!=12) and plus%6 == nxt%6, 'next branch')
    check(d['comparisons'] == [dict(pair=list(p),same_cast=x,same_cast_and_line=y)
                               for p,(x,y) in counts.items()], 'all pairs')
    check(counts['sum_order','only_name'] == [36,12], 'two errors')
    b = d['next_branch_test']
    check([b['same_first'],b['hai_add'],b['hai_next'],b['difference']] == [11,13,1,12], 'wrap')
    check(b['same_move_if_added'] and b['day_rollover'] is None, 'conditional')
    check(d['ledger']['new_rules'] == d['ledger']['new_predictive_validation'] == 0, 'scope')
    print(f'B1060 PASS {checks} checks / 288 states / six pairwise comparisons')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
