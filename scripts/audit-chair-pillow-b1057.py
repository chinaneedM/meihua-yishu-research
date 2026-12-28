"""Offline comparison of six witnesses, with text and commentary kept distinct."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def load(filename):
    return json.loads((DOCS / filename).read_bytes())


def main():
    audit = 'CHAIR-AND-PILLOW-B1057.json'
    d = load(audit)
    w = d['witnesses']
    sources = {x['id']: x for x in load('SOURCE-REGISTRY-R1.json')['sources']}
    older = load('HIDDEN-SILVER-AND-LOST-OBJECT-EVIDENCE-B990.json')['witnesses']
    checks = 0

    def check(value, context):
        nonlocal checks
        if not value:
            raise ValueError(context)
        checks += 1

    ids = dict(Y=1296, W=4, K=36, N=2418, S=309, T=280)
    check(set(w) == set(ids), 'witness set')
    for k, i in ids.items():
        item = w[k]
        sid = f'MH-S-{i:04d}'
        check(item['source'] == sid, k)
        receipt = sources[sid]['recheck_B1057']
        check(receipt['audit'] == 'docs/' + audit, k)
        check(receipt['pages'] == (item.get('viewed') or list(map(int,item['images']))), k)
    for k, old in [('W',older['C']),('K',older['K']),('Y',load(
            'MING-DUI-SEASONS-AND-PREFACE-BOUNDARY-B994.json')['witnesses']['Y'])]:
        check(all(w[k][f] == old[f] for f in ('url','sha256','pages')), k)
    check(w['N'] == older['N'], 'N')
    for page in ('9','10'):
        check(w['S']['images'][page] == older['s']['images'][page], 'S' + page)
    check(w['T']['images']['56'] == load('OBJECT-COMMENTARIES-B1055.json')[
        'witnesses']['t']['images']['56'], 'T56')
    new = {'T17':'30f0865f0081','T19':'ac6d8c43f5c9','T20':'085ad77f2b13',
           'T21':'d8bfbd28e81b','T22':'ff3fdd275da6','T26':'84c28c64320f',
           'T27':'73a7f262b709','T28':'d23ceb1365b0','S11':'d7da6a696460'}
    for key, prefix in new.items():
        k, n = key[0], key[1:]
        view = w[k]['images'][n]
        check(view['sha256'].startswith(prefix) and len(view['sha256']) == 64, key)
        suffix = 'THKK-22641-' + n.zfill(4) + '.tif' if k == 'T' else '/911921/R0000011/'
        check(suffix in view['url'] and view['canvas'].endswith(n), key)
    check(len(new) == d['ledger']['new_page_coverage'] and list(new) == d['new_views'], 'coverage')
    rows = d['chair']
    check([r['code'] for r in rows] == ['Y','K','N','W','T','T注','S'], 'chair')
    for r, fields in zip(rows, ['?00','100','100','000','100','110','111']):
        for field, c in zip(('input','inscription','retelling'), fields):
            text = r[field]
            check(('?' if '？' in text else str(int('時' in text))) == c, (r['code'],field))
        check(r['actual_input'] is None and r['actual_break'] is None, r['code'])
        check(r['independent_record'] is False, r['code'])
    check(rows[0]['action'] == '坐一椅' and all(
        r['action'] == '置一椅' for r in rows[1:5]), 'verb')
    p = d['pillow']
    check(p['narrative'].index('鼠走枕破') < p['narrative'].index('取视')
          and p['first_seen'] == 'after_break', 'order')
    check('重四' in p['inscription'] and '十四' in p['gloss'], 'layers')
    check(len(p['inscription']) == p['note_count'] == 17, 'length')
    for label in ('重四','十四','廿四'):
        check(len(p['inscription'].replace('重四',label)) == p['length_controls'][label] == 17, label)
    check(all(p[x] is None for x in ('production_time','placement_time','date_of_inquiry')), 'unknown')
    v, silver, note = d['join']
    check(v['role'] == 'visitor' and v['value'].count('某') == 4, 'placeholders')
    check(silver['value'] is None and note['target'] is None, 'no borrowing')
    check('水澤節二爻變' in note['value'] and note['role'] == 'retrospective_comment', 'T22')
    check(d['ledger']['new_predictive_validation'] == 0 and d['ledger']['new_cases'] == 0, 'scope')
    print(f'B1057 PASS {checks} checks / 6 witnesses / 7 chair readings')
    if checks != d['verification']['checks']:
        raise ValueError('check count')


if __name__ == '__main__':
    main()
