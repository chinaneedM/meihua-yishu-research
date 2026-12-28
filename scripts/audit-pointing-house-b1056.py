"""Check source identity and the direction of time information, not the anecdote."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def load(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    d = load('POINTING-AT-A-HOUSE-B1056.json')
    registry = {s['id']:s for s in load('SOURCE-REGISTRY-R1.json')['sources']}
    checks = 0

    def check(ok, msg):
        nonlocal checks
        if not ok:
            raise ValueError(msg)
        checks += 1

    refs = {
        'A': (1604,'f38d3a510c1a',80,[40,45,46,71,74,75]),
        'J': (2666,'bfddb0f7ce91',157,[98,110,111]),
        'F': (2667,'8896c2926a36',150,[2,21,22,23]),
        'B': (2668,'2ced77202714',76,[2,3,54]),
        'C': (2669,'55f74629b36c',137,[79,80,81])}
    views = set()
    for k,(number,start,n,indices) in refs.items():
        r = d['files'][k]
        check(r['id']==f'MH-S-{number:04d}' and r['url']==registry[r['id']]['url'], 'ID')
        check(len(r['sha256'])==64 and r['sha256'].startswith(start) and r['pages']==n, 'file')
        check(list(map(int,r['view_sha256']))==indices, 'loci')
        for value in r['view_sha256'].values():
            check(len(bytes.fromhex(value))==32 and value not in views, 'view')
            views.add(value)
    check(len(views)==d['ledger']['new_page_coverage']==19, 'coverage')
    for key in ('MH-S-0006','MH-S-1617'):
        check(d['web_rechecks'][key]==registry[key]['recheck_B1056'], 'transcription')
    t = load('OBJECT-COMMENTARIES-B1055.json')['witnesses']['t']['images']['55']
    check(t['sha256']==d['annotation']['sha256'], 'annotation')
    a = {r['code']:r for r in d['alignment']}
    check(len(d['alignment'])==len(a)==6, 'rows')
    for code in 'AJFBTV':
        check(a[code]['ruin']==dict(T='其年月日時',B='某年日月').get(code,'某年月日'), 'order')
        check(a[code]['origin']=='起於何時', 'knowledge')
        check(a[code]['includes_two_cheng_comment']==(code in 'AJFB'), 'comment')
        check(a[code]['sequence']==('始終' if code in 'AV' else '終始'), 'word order')
    fields = ('house','nearby','doubling','thunder')
    features = {p['id']:tuple(k for k in fields if p[k]) for p in d['passages']}
    check(features['upper']==('house','thunder'), 'upper')
    check(features['lower']==features['outside']==('nearby','doubling','thunder'), 'lower')
    check(features['collection']==('house','doubling'), 'collection')
    report, rule, gloss = d['role_tests']
    check(report['origin']==report['ruin']=='claimed_knowledge'
          and not report['specified_hour_input'], 'report')
    check(rule['origin']==gloss['origin']=='proposed_input'
          and not rule['specified_hour_input'] and gloss['specified_hour_input'], 'input')
    for row in d['role_tests']:
        check(all(row[k] is None for k in ('example_date','algorithm','independent_result')), 'unknown')
    print(f'B1056 {checks} checks passed')
    if checks != d['verification']['checks']:
        raise ValueError('count')


if __name__ == '__main__':
    main()
