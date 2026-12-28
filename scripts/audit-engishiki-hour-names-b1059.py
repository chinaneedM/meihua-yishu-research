"""Keep observed clock labels, drum counts and the casting rule independent."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def read(path):
    return json.loads((DOCS / path).read_bytes())


def main():
    audit = 'ENGISHIKI-AND-HOUR-NAMES-B1059.json'
    d = read(audit)
    sources = {x['id']:x for x in read('SOURCE-REGISTRY-R1.json')['sources']}
    prev = read('SI-HOUR-AND-JIE-B1058.json')
    checks = 0

    def check(ok, context):
        nonlocal checks
        if not ok:
            raise ValueError(context)
        checks += 1

    for i,k in enumerate('KJCUW',2670):
        s = sources[f'MH-S-{i:04d}']
        check(d['refs'][k] == dict(url=s['url'],source=s['id'],locator=s['locator']), k)
        check(s['audit'] == 'docs/' + audit, k)
    views = d['files']
    for k,prefix in dict(K15='d3904feb5798',K16='cfe6aff75ee1',K17='940d941696d5',
                         insert='eb43c1394d58',J='07681f243a55',U='86931ec94fd8',
                         W='d424258471fa').items():
        check(views[k]['sha256'].startswith(prefix) and views[k]['bytes'] > 0, k)
    check(views['insert']['url'].split('.jp2/')[0] == views['K16']['url'].split('.jp2/')[0],
          'crop belongs to K16')
    check(views['T38'] == prev['witnesses']['T']['images']['38'], 'T38')
    check(d['ledger']['new_page_coverage'] == 3+2, 'three K views, two J pages')
    gate, signals, table, insert, objects = d['layers']
    check((gate['rounds'],gate['per_round']) == (2,12), 'gate')
    check(signals['bell'] == '鐘依刻數' and signals['volume'] == '並平聲', 'scope')
    check(insert['date'] is None and not insert['original_edition_layer'], 'undated slip')
    check(table['formula_for_divination'] is None and objects['modern_boundary'] is None, 'limits')
    check(table['printed'] == [9,18,27,36,45,54]*2, 'T38')
    check(signals['pairs'] == ['子午','丑未','寅申','卯酉','辰戌','巳亥'], 'pairs')
    drums = {b:n for pair,n in zip(signals['pairs'],signals['strikes']) for b in pair}
    check(len(drums) == len(d['rows']) == 12, 'twelve branches')
    digits = {b:x for group in insert['pairs'] for b,x in zip(group,insert['digits'])}
    check(digits == drums, 'digit labels')
    for i,b in enumerate('子丑寅卯辰巳午未申酉戌亥'):
        row = d['rows'][i]
        p = table['printed'][i]
        delta = p - (table['printed'][i-1] if i not in (0,6) else 0)
        check((row['branch'],row['ordinal'],row['product']) == (b,i+1,p), b)
        check(p == 9*(i%6+1) and delta == row['delta'] == 9, b)
        check(p%10 == row['unit'] == digits[b] == row['drum'] == 9-i%6, b)
        check(row['same_addition'] == (i+1 == drums[b]), b)
        check(row['same_lower'] == ((i+1)%8 == drums[b]%8), b)
        check(row['same_move'] == ((i+1)%6 == drums[b]%6), b)
    for key, expected in dict(same_lower='子辰未亥',same_move='丑辰未戌',same_addition='辰未').items():
        check(''.join(x['branch'] for x in d['rows'] if x[key]) == expected, key)
    for unit,count in [('six',6),('twelve',12)]:
        for key,n in [('products','product'),('drum','drum'),('increments','delta')]:
            check(d['sums'][unit+'_'+key] == sum(x[n] for x in d['rows'][:count]), key)
    check((table['day'],table['night'],table['total']) == (54,54,108), 'printed')
    check(d['sums']['six_increments'] == 54 and d['sums']['twelve_increments'] == 108, 'blocks')
    check((d['sums']['six_products'],d['sums']['six_drum']) == (189,39), 'sum alternatives')
    si = d['test_si']
    row = d['rows'][5]
    values = dict(ordinal=row['ordinal'],drum=row['drum'],product=row['product'],units=row['unit'])
    for k,n in values.items():
        check(si[k] == n, k)
    s = sum(prev['model'][key] for key in ('year','month','day'))
    hits = [k for k,n in values.items() if (s%8,(s+n)%8,(s+n)%6) == (6,2,2)]
    check(hits == si['solve_jie'] == ['drum','units'], 'same answer')
    check(len({values[k] for k in hits}) == si['count_of_distinct_matching_values'] == 1, 'dependence')
    check(d['ledger']['new_predictive_validation'] == d['ledger']['new_rules'] == 0, 'research only')
    print(f'B1059 PASS {checks} checks / 12 labels / all 6 pairs / 2 prints')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
