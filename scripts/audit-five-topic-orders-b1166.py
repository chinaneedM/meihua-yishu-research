"""Compare complete title positions, keeping raw, glossed and ordinal fields apart."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


def earlier(batch):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%batch)).read_text())


def heading(text):
    return text.replace('拾陸', '十六').replace('拾捌', '十八')


def compare(rows):
    result = {}
    for ref, col in [('K', 2), ('T', 4), ('J', 4), ('W', 6)]:
        def mismatches(include_side):
            return [i for i, row in enumerate(rows, 1) if i not in (3,4,17)
                    and heading('飲食占第七' if include_side and i == 7 else row[1]) != row[col]]
        main = mismatches(False)
        side = mismatches(True)
        result[ref] = dict(scored=15, excluded=[3,4,17], main_diff=main, with_side_diff=side,
                           main_equal=15-len(main), with_side_equal=15-len(side))
    return result


def check(d):
    table = d['parallel']
    rows = table['rows']
    readings = d['readings']
    prev = earlier(1165)['data']['evidence']
    source = {r['physical_page']:r['sha256'] for r in prev}
    hist = earlier(953)['witnesses']
    corrected = earlier(957)
    comp = compare(rows)
    idx = corrected['index']['rows']
    ref = {('keio',i): tuple(r[2:4]) for i,r in enumerate(rows,1)}
    for k in ('ndl','kyushu'):
        ref.update({(k,i): tuple(r[4:6]) for i,r in enumerate(rows,1)})
    j = hist['kyushu']['inherited_title_sequence']
    seq = [r[4] for r in rows]
    checks = dict(
        rows=len(rows) == len(readings) == 18 and [r['n'] for r in readings] == list(range(1,19)),
        positions=[r[0] for r in rows] == [r['page'] for r in readings] ==
            [59,60,65,66,67,69,70,71,72,73,74,74,75,76,76,79,81,82],
        receipts=all(r['page_sha256'] == source[r['page']] for r in readings),
        key_spots=(rows[2][1],rows[3][1],rows[6][1],rows[12][1],rows[16][1]) ==
            ('〔家？〕宅占第三','婚相占第四','飲占第七','行人占第十三','官訟占第十□'),
        numbering=[r['resolved_number'] for r in readings] == list(range(1,17))+[None,18],
        alternate=readings[3]['heading'] == '婚姻占' and rows[3][1] == '婚相占第四',
        dual=all(heading(r[1]) == heading((a['heading']+a['numeral']).replace('産','產')) for r,a in
                 zip(rows, readings) if a['n'] not in (3,4)),
        side=readings[6]['side'] == '食' and '占' in rows[6][1] and '食' not in rows[6][1],
        prior_index=len(idx) == 54 and ref == {(r['book'], r['position']):
            (r['heading'],r['heading_at']) for r in idx},
        keio=corrected['heading_correction']['expanded'] == rows[6][2] == '飲食第七',
        printed=seq == hist['ndl']['inherited_title_sequence'] and j == seq[:4]+['生產占第五']+seq[4:],
        wenming=[r[6] for r in rows] == hist['wenming']['inherited_title_sequence'],
        two_closings=all(v['number_phrases'][:2] == [('十七' if k in ('ndl','kyushu') else '十八')+'章',
                        '十八占'] for k,v in hist.items()),
        extra=j.count('生產占第五') == 2 and seq.count('生產占第五') == 1,
        scores=comp == d['comparison'],
        k=comp['K']['main_diff'] == comp['K']['with_side_diff'] == [7],
        w=comp['W']['main_diff'] == [5,7] and comp['W']['with_side_diff'] == [5],
        controls=comp['T'] == comp['J'] and comp['T']['main_equal'] == 3,
        page_count=d['page_count_by_source'] == {},
        sources=all((ROOT/p.split('#')[0]).is_file() for p in table['paths'].values()))
    assert all(checks.values()), [k for k,v in checks.items() if not v]
    return checks


if __name__ == '__main__':
    rec = earlier(1166)
    assert check(rec['data']) == rec['review']['checks']
    print('B1166', len(rec['review']['checks']), 'PASS')
