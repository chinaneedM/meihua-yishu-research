"""Preserve disagreements even when two single changes would harmonize the text."""
from pathlib import Path
import json
import argparse
from hashlib import sha256


ROOT = Path(__file__).resolve().parents[1]


def record(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def normalized(text):
    return text.translate(str.maketrans('體尅剋', '体克克'))


def compare(rows):
    home = {r['subject']+r['object']:r['outcome'] for r in rows if r['place']=='K30'}
    report = []
    for r in rows:
        if r['place'] not in ('K36','K37','N86'):
            continue
        edge = r['subject']+r['object']
        report.append(dict(place=r['place'], direction=edge[0]+'克'+edge[1],
                           ending=r['outcome'], matches_household=(r['outcome']==home[edge])))
    return report


def check(d,directory=None):
    old = record(954)
    prior = record(949)
    notes = old['physical36_left']
    k = {v['physical']:v for v in old['assets']['files'].values() if 'physical' in v}
    k[27] = record(959)['image_index']['k27']
    words = [normalized(''.join(c['main_text'] for c in p['body_columns']))
             for p in prior['passages'] if p['topic']=='家宅']
    witness = {v['physical_page']:v for v in record(1165)['data']['evidence']}
    rows=d['rows']
    observed=compare(rows)
    checks=dict(
        rechecked=[r['physical'] for r in d['keio']] == [27,30,36,37] and
                  all(r['sha256']==k[r['physical']]['sha256'] for r in d['keio']),
        prior=all(w in normalized(notes['8b']) for w in ('用克体','吉')) and
              '体克用' in normalized(old['evidence'][-1]['reading']),
        raw=all(r['subject']+r['object'] in ('体用','用体') and r['outcome'] in ('吉','凶')
                for r in rows),
        distinct=len(rows) == 7 and len(set(r['id'] for r in rows)) == len(rows),
        parallel=len(words)==3 and all('体克用則家宅吉用克体則家宅凶' in s for s in words),
        same_home=all({(r['subject'],r['object'],r['outcome']) for r in rows if r['place']==q} ==
                      {('体','用','吉'),('用','体','凶')} for q in ['K30','N65–66']),
        contrast=observed == d['comparison'] and [(r['place'],r['direction'],r['ending']) for r in observed]
                 == [('K36','用克体','吉'),('K37','体克用','吉'),('N86','用克体','凶')],
        mismatch=[r['place'] for r in observed if not r['matches_household']]==['K36'],
        ambiguity=rows[-1]['uncertain'] and '〔' in rows[-1]['visible'] and d['emendation'] is None,
        controls=set(d['N_checks']) == {'56','58','65','66','76','82','86'} and
                 all(witness[int(p)]['sha256']==h for p,h in d['N_checks'].items()),
        counts=d['page_count_by_source']=={})
    if directory:
        checks['files']=all(sha256((directory/('k%d.jpg'%r['physical'])).read_bytes()).hexdigest()
                            == r['sha256'] for r in d['keio']) and all(
                            sha256((directory/('new-%s.png'%p)).read_bytes()).hexdigest()==h
                            for p,h in d['N_checks'].items())
    assert all(checks.values()), [k for k,v in checks.items() if not v]
    return checks


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path)
    args=parser.parse_args()
    rec=record(1174)
    assert check(rec['data']) == rec['review']['checks']
    print('B1174', len(check(rec['data'],args.directory)), 'PASS')
