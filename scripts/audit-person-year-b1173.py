"""Compare conditional year inputs. No age or birth data are inferred for historical persons."""
from collections import Counter
from hashlib import sha256
from itertools import product, combinations
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[1]
POSITIONS = runpy.run_path(str(ROOT/'scripts/audit-three-positions-b1172.py'))['positions']


def load(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def inputs(year,age):
    birth = (year-age) % 12 + 1
    return [year, birth, age, 0, year+birth]


def charts(year,age,md,h):
    return [POSITIONS(md+value,h) for value in inputs(year,age)]


def analyze():
    hist = Counter()
    pairs = Counter()
    for y,a in product(range(1,13),range(1,25)):
        v = inputs(y,a)
        assert (v[1]+a-2)%12+1 == y
        hist[len(set(x%24 for x in v[:3]))] += 1
        hist['all_five'] += int(len(set(x%24 for x in v)) == 5)
        for i,j in combinations(range(5),2):
            pairs[str(i)+str(j)] += int((v[i]-v[j]) % 24 == 0)
    return dict(year_age_pairs=288,
                core_classes=[hist[n] for n in (1,2,3)], all_five_distinct=hist['all_five'],
                equal_pairs=dict(pairs), values=inputs(6,18), example=charts(6,18,19,4))


def check(d,directory=None):
    old = load(954)
    assets = {v['physical']:v for v in old['assets']['files'].values() if 'physical' in v}
    v = analyze()
    prior = load(1172)['data']
    # All modeled inputs fit in 0..24. A single shared translation covers every month, day and hour.
    equivalence = all((POSITIONS(s+i,h) == POSITIONS(s+j,h)) == ((i-j)%24 == 0)
                      for i,j in combinations(range(25),2)
                      for s,h in product(range(24),range(1,13)))
    tests = dict(
        assets=[r['physical'] for r in d['keio']] == [3,30,36,37],
        recovered=all(assets[r['physical']]['sha256'] == r['sha256'] and
                      assets[r['physical']]['url'] == r['url'] for r in d['keio']),
        readings='當年' in old['physical36_left']['2a'] and '不置' in old['physical36_left']['2a'],
        gap='或二或三' in old['physical36_left']['5b'] and '或五或六' in old['physical36_left']['6a'],
        interval=any('一二三' in r[2] and '四五六' in r[2] for r in prior['observations']),
        analogies=equivalence and d['models'] == v,
        core=v['core_classes'] == [1,45,242] and sum(v['core_classes']) == 288,
        other=v['all_five_distinct'] == 230 and v['equal_pairs']['34'] == 2,
        equality=v['equal_pairs'] == {'01':24,'02':12,'03':0,'04':0,'12':12,'13':0,
                                      '14':0,'23':12,'24':0,'34':2},
        example=v['values']==[6,1,18,0,7] and v['example'] ==
            [[1,5,5],[4,8,6],[5,1,5],[3,7,5],[2,6,6]],
        cycle=all(charts(y,a,19,4)==charts(y,a+24,19,4)
                  for y,a in product(range(1,13),range(1,25))),
        age_pair=inputs(1,1)==[1,1,1,0,2] and inputs(12,24)==[12,1,24,0,13],
        null=d['default_when_missing'] is None and d['page_count_by_source']=={})
    if directory:
        tests['files']=all(sha256((directory/('k%d.jpg'%r['physical'])).read_bytes()).hexdigest()
                           == r['sha256'] for r in d['keio'])
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path)
    args=parser.parse_args()
    rec=load(1173)
    assert check(rec['data']) == rec['review']['checks']
    print('B1173', len(check(rec['data'],args.directory)), 'PASS')
