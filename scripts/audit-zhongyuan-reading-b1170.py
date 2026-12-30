"""Verify separate fields for a rhyme class, its reassignment and the chosen weight."""
from pathlib import Path
import json
from hashlib import sha256


ROOT = Path(__file__).resolve().parents[1]


def read(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def profile(syllables, preserve):
    weights = {'平聲／陽': 1,'平聲／陰': 1,'去聲': 3,'入聲作去聲': 4 if preserve else 3}
    w = [weights[s['tone']] for s in syllables]
    a,b = sum(w[:3]),sum(w[3:])
    return dict(numbers=w,upper=a,lower=b,total=a+b,line=(a+b-1)%6+1)


def baseline():
    d = read(166)
    return sorted(r['physicalPage'] for r in d['lexical']+d['contextImages'])


def check(d, directory=None):
    old = set(baseline())
    pages = [r['page'] for r in d['evidence']]
    rows = d['syllables']
    prev = read(166)['lexical']
    a,b = [profile(rows,x) for x in [True,False]]
    tests = dict(
        source=d['pdf']['pages'] == 39 and d['pdf']['bytes'] == 10259528,
        unique=len(set(pages)) == len(pages) == 17 and all(1<=p<=39 for p in pages),
        intersection=sorted(old.intersection(pages)) == [3,13,16,18,19,29,34,36],
        additions=d['new_pages'] == sorted(set(pages)-old) == [2,4,5,6,7,8,12,17,33],
        count=d['page_count_by_source'] == {'MH-S-0271':9} and len(old|set(pages)) == 21,
        images=all(len(bytes.fromhex(r['sha256'])) == 32 for r in d['evidence']),
        names=''.join(r['head'] for r in rows) == '今日動靜如何',
        coords=all(r['page'] in pages and all(0<i<1800 for i in r['xy']) for r in rows),
        locators=[(r['head'],r['page']) for r in rows] == [(r['char'],r['physicalPage']) for r in prev],
        glyph=rows[4]['tone'] == rows[5]['tone'] == '平聲／陽' and rows[3]['glyph'] == '静',
        placement=rows[1]['tone'] == '入聲作去聲' and rows[2]['tone'] == rows[3]['tone'] == '去聲',
        records=[a,b] == d['models'],
        preserve=a['numbers'] == [1,4,3,3,1,1] and (a['upper'],a['lower'],a['total'],a['line']) == (8,5,13,1),
        assign=b['numbers'] == [1,3,3,3,1,1] and (b['upper'],b['lower'],b['total'],b['line']) == (7,5,12,6),
        only_ri=[i for i,(x,y) in enumerate(zip(a['numbers'],b['numbers'])) if x!=y] == [1],
        cross_check=read(1169)['data']['results']['six_syllables'][1:3] == [a['total'],a['line']])
    if directory:
        tests['pdf_file'] = sha256((directory/'zy.pdf').read_bytes()).hexdigest() == d['pdf']['sha256']
        tests['page_files'] = all(sha256((directory/r['image']).read_bytes()).hexdigest() == r['sha256']
                                  for r in d['evidence'])
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory', type=Path)
    args = parser.parse_args()
    record = read(1170)
    assert check(record['data']) == record['review']['checks']
    print('B1170', len(check(record['data'],args.directory)), 'PASS')
