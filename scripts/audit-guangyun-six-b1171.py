"""Source position and explicit formal controls for a six-character reading."""
import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[1]
EARLIER = runpy.run_path(str(ROOT/'scripts/audit-speech-and-sign-b1169.py'))
CHARS = '今日動靜如何'


def load(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json' % n)).read_text())['data']


def cast(row):
    return EARLIER['make'](sum(row[:3]), sum(row[3:]))


def tests_of_identification():
    reference = (1,4,3,3,1,1)
    def agrees(r):
        a,b = sum(r[:3]), sum(r[3:])
        return a%8 == 0 and b%8 == 5 and (a+b)%6 == 1
    matches = [r for r in product(range(1,5),repeat=6) if agrees(r)]
    def remaining(known):
        return [r for r in matches if all(r[i]==reference[i] for i in known)]
    for n in range(7):
        minimal = [''.join(CHARS[i] for i in s) for s in combinations(range(6),n)
                   if len(remaining(s)) == 1]
        if minimal:
            break
    return dict(formal_universe=4**6,matching=len(matches),
                sums=sorted([list(x) for x in {(sum(r[:3]),sum(r[3:])) for r in matches}]),
                smallest_known_sets=minimal,
                fix_ping=[list(r[1:4]) for r in remaining([0,4,5])],
                fix_ri_dong_jing=[list(r) for r in remaining([1,2,3])])


def models(rows):
    z = load(1170)
    return [dict(name=k,values=v,cast=cast(v)) for k,v in [
        ('廣韻',[{'平聲':1,'上聲':2,'入聲':4}[r['tone']] for r in rows]),
        ('中原保留入類',z['models'][0]['numbers']),
        ('中原用所派聲',z['models'][1]['numbers'])]]


def check(d, directory=None):
    rows = d['lexical']
    vals = models(rows)
    z = tests_of_identification()
    evidence = {r['page'] for r in d['evidence']}
    tests = dict(
        pdf=d['pdf']['pages'] == 307 and d['pdf']['bytes'] == 122653575,
        transcription=''.join(r['char'] for r in rows) == CHARS,
        locators=[r['page'] for r in rows] == [117,262,132,172,35,87],
        heads=''.join(r['head'] for r in rows) == '金日動靜如何',
        cuts=[r['fanqie'] for r in rows] == ['居吟切','人質切','徒揔切','疾郢切','人諸切','胡歌切'],
        support=all(r['page'] in [p for p,n in r['evidence']] for r in rows),
        pages={p for r in rows for p,n in r['evidence']} == evidence and
              len(evidence) == len(d['evidence']) == 17 and d['page_count_by_source'] == {'MH-S-3009':17},
        digest=all(len(bytes.fromhex(r['sha256'])) == 32 for r in d['evidence']),
        replay=vals == d['profiles'],
        guangyun=vals[0]['values'] == [1,4,2,2,1,1] and vals[0]['cast'] == ['艮震',11,5,'巽震'],
        mixed=vals[1]['cast'] == load(1169)['results']['six_syllables'] == ['坤巽',13,1,'坤乾'],
        assigned=vals[2]['cast'] == ['艮巽',12,6,'坤巽'],
        formal=d['identification'] == z and z['matching'] == 12*6 and z['sums'] == [[8,5]],
        disclose=z['smallest_known_sets'] == ['今日靜','今動靜','日動靜'],
        directions=z['fix_ping'] == [[3,4,3],[4,3,3]] and z['fix_ri_dong_jing'] == [vals[1]['values']])
    if directory:
        tests['pdf_bytes'] = sha256((directory/'gy.pdf').read_bytes()).hexdigest() == d['pdf']['sha256']
        tests['receipts'] = all(sha256((directory/r['image']).read_bytes()).hexdigest()==r['sha256']
                                for r in d['evidence'])
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path)
    args = parser.parse_args()
    rec = json.loads((ROOT/'docs/GUANGYUN-SIX-B1171.json').read_text())
    assert check(rec['data']) == rec['review']['checks']
    print('B1171', len(check(rec['data'],args.directory)), 'PASS')
