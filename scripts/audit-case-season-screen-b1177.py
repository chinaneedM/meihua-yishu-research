"""B1177. Test the filter and the arithmetic, not the palaeographic readings."""
from pathlib import Path
import json
from hashlib import sha256
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


def prior(n):
    path, = DOCS.glob(f'*-B{n}.json')
    return json.loads(path.read_text(encoding='utf-8'))


def chart(parts):
    s = sum(parts[:-1])
    t = s + parts[-1]
    names = '乾兑离震巽坎艮坤'
    top, bottom = (names[(n-1) % 8] for n in (s, t))
    moving = (t-1) % 6 + 1
    return [s, t, top, bottom, moving, top if moving <= 3 else bottom]


def classify(table, trigram, season):
    yes, no = table[season]
    return '旺' if trigram in yes else '衰' if trigram in no else '未列'


def check(data):
    base = prior(960)
    paths = {p['key']:p for p in base['paths'] if p['key'] != 'plaque2'}
    names = {k for k, p in paths.items() if p['mode'] == 'calendar'}
    dated = {(k, b) for k in names for b, pos in paths[k]['locations'].items() if pos != '-'}
    dated.update((k, 'h') for k in names if data['h_heads'].get(k))
    rows = data['readings']
    seen = {(r['key'],r['book']) for r in rows}
    scored = [r for r in rows if r['seasonal_body_predicate'] and r['date_rule']]
    t = data['table_w13']
    evidence = {i:base['image_index'][i] for i in ('n11','n12','q12','q13','k12')}
    evidence.update({'book':prior(1165)['data']['pdf'],'w':prior(959)['originals']['f10']})
    tests = {
        'original_assets':data['assets'] == evidence,
        'same_ten_heads':len(paths)==10 and set(data['h_heads'])==set(paths),
        '39_plus_10':sum(pos!='-' for p in paths.values() for pos in p['locations'].values())==39
                      and len(set(data['h_heads'].values()))==10,
        'only_two_calendar_examples':names=={'plum','peony'} and set(data['cases'])==names,
        'no_keio_date_backfill':('plum','k') not in dated and ('peony','k') in dated,
        'four_and_five':dated==seen and len(rows)==len(seen)==9,
        'local_text':all(r['loc'] and r['local_reason'] for r in rows),
        'parts_and_charts':all(z['parts']==paths[k]['parts'] and chart(z['parts'])==z['chart']
                               for k,z in data['cases'].items()),
        'observed_body':all(r['body']==data['cases'][r['key']]['chart'][-1] for r in rows),
        'spring_winter_earth':t=={'春':['震巽','坤艮'],'冬':['坎','离'],'土':['坤艮','坎']},
        'counterfactual':all(z['conditional']==[classify(t,z['chart'][-1],s) for s in z['if_seasons']]
                             for z in data['cases'].values()),
        'no_implicit_weakness':data['cases']['peony']['conditional']==['旺','未列']
                               and data['cases']['plum']['conditional']==['未列','未列'],
        'fire_not_metal':classify(t,'离','冬')=='衰' and next(r for r in rows if
            (r['key'],r['book'])==('plum','w'))['strong_subject']=='克体之卦',
        'no_season_of_body':not scored and all(r['seasonal_body_predicate'] is None for r in rows),
        'no_absolute_date':all(r['absolute_year'] is None for r in rows),
    }
    if not all(tests.values()):
        raise ValueError([k for k,v in tests.items() if not v])
    return tests


if __name__ == '__main__':
    receipt = prior(1177)
    tests = check(receipt['data'])
    if tests != receipt['review']['checks']:
        raise ValueError('receipt mismatch')
    n = 0
    if len(sys.argv) == 3 and sys.argv[1] == '--directory':
        for k, a in receipt['data']['assets'].items():
            p = Path(sys.argv[2]) / (k + ('.pdf' if k in ('w','book') else '.jpg'))
            if sha256(p.read_bytes()).hexdigest() != a['sha256']:
                raise ValueError(k)
            n += 1
    elif len(sys.argv) != 1:
        raise SystemExit('usage: audit-case-season-screen-b1177.py [--directory DIR]')
    print(f'B1177 PASS {len(tests)} checks, {n} local file hashes, 9 dated readings, 0 explicit seasonal body labels')
