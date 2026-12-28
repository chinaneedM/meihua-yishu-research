"""Check witness boundaries and enumerate indistinguishable triples of events."""
from collections import Counter, defaultdict
from itertools import product, combinations
from pathlib import Path
import json

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def read(n):
    return json.loads(next(DOCS.glob(f'*-B{n}.json')).read_bytes())


def main():
    data = read(1055)
    refs = {r['id']:r for r in json.loads((DOCS / 'SOURCE-REGISTRY-R1.json').read_bytes())['sources']}
    base = read(988)['witnesses']
    checks = 0

    def check(ok, message):
        nonlocal checks
        if not ok:
            raise ValueError(message)
        checks += 1

    for k, nums in [('t',[55,56,57]),('d',[21,22]),('s',[56,57])]:
        w = data['witnesses'][k]
        check(w['manifest_sha256'] == base[k]['manifest_sha256']
              and w['catalog'] == refs[w['source']]['url'], 'witness')
        check(list(map(int,w['images'])) == nums == refs[w['source']]['recheck_B1055']['images'], 'pages')
        for n in nums:
            info = w['images'][str(n)]
            check(info['wh'] == ([3840,2852] if k=='s' else [3871,2581])
                  and len(info['sha256'])==64 and info['canvas'].endswith(str(n)), 'image')
            if (k,n) not in [('t',56),('t',57)]:
                old = {('s',56):982,('d',22):1004}.get((k,n),988)
                check(info['sha256']==read(old)['witnesses'][k]['images'][str(n)]['sha256'], 'older scan')
    readings = data['event_readings']
    check(readings['t']['utensil'] == ['first_arrival','making_complete']
          and readings['s']['utensil']==['first_purchase'] and not readings['d'], 'utensils')
    check(readings['s']['bought_house'] != readings['s']['self_built_house']
          and readings['t']['tree']==readings['s']['tree']==['first_planting'], 'house and tree')
    check([x[-1] for x in data['examples'].values()] == ['不动不占','无故不占','不动不占'], 'reasons')
    model = data['model']

    def project(offset,day,h):
        a = offset+day
        return ((a-1)%8+1,(a+h-1)%8+1,(a+h-1)%6+1)

    for length in [29,30]:
        expected = model['months'][str(length)]
        for offset in range(2,25):
            buckets = defaultdict(list)
            for d,h in product(range(1,length+1),range(1,13)):
                buckets[project(offset,d,h)].append((d,h))
            check(len(buckets) == expected['groups'], 'group count')
            check(Counter(map(len,buckets.values()))==dict(enumerate(expected['sizes'],1)), 'multiplicity')
            pairs = Counter()
            triples = Counter()
            for group in buckets.values():
                for (a,b),(c,d) in combinations(group,2):
                    pairs[c-a,d-b] += 1
                for (a,b),(c,d),(e,f) in combinations(group,3):
                    triples[c-a,d-b,e-c,f-d] += 1
            check([[*a,n] for a,n in sorted(pairs.items())]==expected['pairs'], 'pairs')
            check([[*a,n] for a,n in sorted(triples.items())]==expected['triples'], 'triples')
            check(all(x+z==24 and y+w==0 and {x,z}=={8,16} for x,y,z,w in triples), 'span')
            check(all(len({day+h for day,h in g}) == 2 for g in buckets.values() if len(g)==3),
                  'total alone cannot identify all three')
    off = model['year_number']+model['month_number']
    for _,d,h,a,b,*result in [*model['example'],model['discriminating_control']]:
        check((a,b)==(off+d,off+d+h) and tuple(result)==project(off,d,h), 'example')
    check(len({tuple(row[-3:]) for row in model['example']})==1 and
          model['example'][-1][-3:] != model['discriminating_control'][-3:], 'contrast')
    print(f'B1055 {checks} checks passed')
    if checks != data['verification']['checks']:
        raise ValueError('count')


if __name__ == '__main__':
    main()
