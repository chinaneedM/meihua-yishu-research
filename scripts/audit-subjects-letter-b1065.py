"""Align H and W with and without the small-type note and protect the unfilled letter fields."""
from itertools import product
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'


def load(n):
    path, = DOCS.glob(f'*-B{n}.json')
    return json.loads(path.read_bytes())


def main():
    checks = 0

    def check(ok, label):
        nonlocal checks
        if not ok:
            raise ValueError(label)
        checks += 1
    d = load(1065)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    t = w['T']['images']
    old = load(968)['witnesses']['t']['images']
    for n in ['178','179','180','181']:
        check(t[n]['sha256'] == old[n]['sha256'], n)
    check(d['new_views'] == ['T202','T203','E62'], 'views')
    birth = d['birth']
    compare = birth['comparison']
    prior = load(957)['chapters']['birth']
    for name in ('国会','九州','庆应'):
        record = prior[name]['columns_including_title']
        text = ''.join(record.values()).replace('爲','為')
        check(all(u in text for u in ('用為所生','全卦','陰陽卦相半','日時')), name)
    w67 = prior['文明']['columns_including_title']
    for k,x in birth['W67'].items():
        check(w67['67·'+k] == x, k)

    def clean(s):
        return s.translate(str.maketrans('体克証','體尅證','。　'))

    hcols = [clean(birth['H17'][k]) for k in [*map(str,range(1,9)), '8小右','8小左']]
    wcols = [clean(birth['W67'][str(i)]) for i in range(5,11)]
    htext, wtext = ''.join(hcols), ''.join(wcols)
    for k, cols in [('H',hcols),('W',wcols)]:
        check(list(map(len,cols)) == compare[k+'_counts'], k)
        check(sum(map(len,cols)) == compare[k+'_total'] == 171, k)
        check('陰陽卦爻相生' in ''.join(cols), k)
    check(len(''.join(hcols[:8])) == compare['H_main_positions'] == 148, 'main')
    check(len(hcols[-2]+hcols[-1]) == 23, 'note')
    for text in [htext,wtext]:
        check(text.index('日期用卦') + 1 == compare['date_note_start'] == 149, 'transition')
    check('全卦' in htext and '前卦' in wtext and '不利於男' in htext and '子難完' in htext, 'forms')
    diffs = [[i,a,b] for i,(a,b) in enumerate(zip(htext,wtext),1) if a != b]
    check(diffs == compare['diffs_position_H_W'], 'alignment')
    check([r[0] for r in diffs] == [34,92,122,170], 'positions')
    check(compare['uncertain_H_positions'] == [122,170], 'uncertain')
    disease = d['disease']
    check('病人用為病症' in disease['H22']['1'] and '病人。用為病症' in disease['W']['71c12'], 'roles')
    for a,b in zip(d['via_B951'], load(951)['witness_sections']):
        c = b['columns'][0]
        check(a == dict(source=b['source_id'],at=c['locator'],text=c['main_reading']), a['source'])
    tnotes, enotes = (d['japanese'][k] for k in ['T','E'])
    check('体卦ヲ母トス' in tnotes[1][2] and '用卦ヲ生ム子トス' in tnotes[1][2], 'T role')
    check('病証' in tnotes[7][2] and '病人' in tnotes[8][2], 'T disease')
    check('其ノ座' in tnotes[5][2] and '去年六月/今年四月' in enotes[2][2], 'numbers')
    check('用卦' in enotes[3][2] and '其證ヲ取カタシ' in enotes[4][2], 'date and review')
    check('評註畢' in enotes[5][2] and '古澤白泉' in enotes[6][2], 'scope')
    check(all(x['requester'] is None for x in d['roles']), 'requester')
    l = d['letter']
    check(all(l[k] in enotes[6][2] for k in ('attributed_to','written_evidence','subject','chart')), 'letter')
    check(l['citation_order'] == ['五月廿一日','去二月ヨリ','六月二日ヨリ'], 'time references')
    for field in ('sender','requester','site_of_cast','body','use','first_written','sent',
                  'received','opened','cast_hour','clock_rule','independent_outcome'):
        check(l[field] is None, field)
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
