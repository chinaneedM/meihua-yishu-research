"""Verify a dated discriminator, not a ranking of historical conventions."""
import argparse
from datetime import date,timedelta
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def prior(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def label(d):
    index = d.toordinal()+1721425+49
    return '甲乙丙丁戊己庚辛壬癸'[index%10]+'子丑寅卯辰巳午未申酉戌亥'[index%12]


def discriminator():
    r = prior(1019)['calculation']
    entry = r['data'][1]
    center = date.fromisoformat(entry['civil'])
    earth = '辰戌丑未'
    rows = []
    for day in r['month_and_term_held_fixed']:
        d = center + timedelta(days=day-entry['day'])
        branch = label(d)[1]
        assert branch in '寅卯'+earth
        rows.append(dict(day=day,date=d.isoformat(),cycle=label(d),
                         label_month='木',term_month='土',
                         seasonal_period='土' if day>entry['day'] else '木',
                         day_branch='土' if branch in earth else '木'))
    return rows


def check(d, folder=None):
    old=prior(1019)
    before=prior(1175)
    r=old['calculation']['data'][1]
    rec=prior(959)
    jp=rec['image_index']
    docs = {k:jp[k] for k in ['n36','q36','k27']}
    docs.update(w=rec['originals']['f10'],ise39=old['witnesses']['Ise10']['images']['39'])
    entries=d['witness_rows']
    probe=discriminator()
    test_cols = ['label_month','term_month','seasonal_period','day_branch']
    tests=dict(
        matching=set(d['downloads']) == set(docs) and all(
            v['url']==docs[k]['url'] and v['sha256']==docs[k]['sha256'] for k,v in d['downloads'].items()),
        old=before['entries'][0]['id']=='MH-LEX-0135' and 'MH-S-2642' in before['entries'][0]['support'],
        corrected=d['correction']['use']==old['witnesses']['Ise10']['source']=='MH-S-2648' and
                  old['witnesses']['Ise9']['source']==d['correction']['wrong_for_example']=='MH-S-2642',
        year=(r['day'],r['entry_day'],r['month'])==(27,'戊寅','十年闰二月'),
        dates=probe == d['probe'] and [r['cycle'] for r in probe] == ['丁丑','己卯'],
        four=[''.join(row[k] for row in probe) for k in test_cols] == ['木木','土土','木土','土木'],
        independence=all(len({r[k] for k in test_cols})==2 for r in probe),
        sources=[x['source'] for x in entries]==['MH-S-2835','MH-S-0036','MH-S-2418','MH-S-2416','MH-S-0004'],
        printing=[e['strong'] for e in entries]==['土用','用','用','用','月'],
        contrast=[e['weak'] for e in entries]==[None,None,'用','用','月'],
        ambiguity=entries[1]['margin'] is not None and d['adopted_rule'] is None,
        controls=prior(1093)['parallel']['W60']['page']==['艮兌','坎'],
        scope=d['page_count_by_source']=={})
    if folder:
        tests['files']=all(sha256((folder/v['filename']).read_bytes()).hexdigest()==v['sha256']
                           for v in d['downloads'].values())
        tests['manuscript']=all(sha256((folder/('new-%s.png'%n)).read_bytes()).hexdigest()==h
                                for n,h in d['N_checks'].items())
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path)
    args = parser.parse_args()
    rec=prior(1176)
    assert check(rec['data'])==rec['review']['checks']
    print('B1176',len(check(rec['data'],args.directory)),'PASS')
