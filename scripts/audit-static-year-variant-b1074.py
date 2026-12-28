"""Collate the static chapter, keeping image readings separate from hypotheses."""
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
    d = load(1074)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'SD':
            check(x['source'] == 'MH-S-0157' and 'XYXKRMHYS/chapter/1mmjr2mzx338z' in x['url'], k)
            check(x['kind'] == 'web_transcription' and 'images' not in x, k)
        elif k in ('D','S'):
            if k == 'S' and int(d['batch'][1:]) >= 1069:
                check(x['manifest_sha256'] == load(1068)['witnesses']['S']['manifest_sha256'], 'S')
                for n,r in x['images'].items():
                    check(r['canvas'].endswith('/'+n) and f'/R{int(n):07d}/' in r['url'], n)
                    check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
                continue
            prev = load(984 if k == 'D' else 986)['witnesses'][k.lower()]
            check(x['manifest_sha256'] == prev['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r == prev['images'][n], (k,n))
        elif k == 'm':
            check(x['manifest_sha256'] == load(991)['witnesses']['m']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'THKK-22644-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0 and min(r['wh']) > 0, n)
        elif 'pdf_identity_from' in x:
            y = load(int(x['pdf_identity_from'][1:]))['witnesses'][k]
            check(all(x[j] == y[j] for j in ('source','url','sha256','bytes','pages')), k)
            check(list(map(int,x['images'])) == x['viewed'], k)
            for n,r in x['images'].items():
                check(f"/page{n}-{r['wh'][0]}px-" in r['url'] and int(n) <= x['pages'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif 'file_url' in x and 'images' in x:
            for n,r in x['images'].items():
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'H1':
            f = load(964)['originals'][0]
            check([x[j] for j in ('source','url','sha256','bytes','pages')] ==
                  [f[j] for j in ('source','file_url','sha256','bytes','pdf_pages')], k)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'] + d['ledger']['new_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    z = d['static']
    h = z['H51c2']+z['H51c3']
    civil = z['W93c3']+z['W93c4']
    a = d['apparatus']
    check(z['H51c1'] == z['W93c2'] == '靜占', 'heading')
    check(z['H51c4'] == z['W93c5'] == '觀物洞玄歌', 'following heading')
    check(len(h) == a['H_length'] == 38 and len(civil) == a['W_length'] == 39, 'length')
    check('全卦月日值' in h and '年' not in h and '全卦年月日值' in civil, 'year')
    check(a['W_circles'].replace('。','') == civil and '年月日。值' in a['W_circles'], 'points')
    check(a['H_circles'] is None, 'do not infer punctuation')
    check(a['slots'] == [['應占后','或','在'],['無外卦后','則','即'],['全卦后','','年']], 'variants')
    aligned = h
    for where,x,y in a['slots']:
        token = where[:-1]
        check(aligned.count(token+x) == 1, token)
        aligned = aligned.replace(token+x,token+y)
    check(aligned == civil, 'exact normalized diff')
    check(w['SD']['reading'] == load(857)['variants'][0]['shidian'] == '全卦月日', 'web recheck')
    check(w['SD']['base_scan'] is a['direct_descent'] is a['earlier_reading'] is None, 'lineage')
    for key in ('H','W'):
        crop = d['crops'][key]
        x,y,u,b = crop['xyxy']
        wide,tall = crop['raster']
        check(0 <= x < u <= wide and 0 <= y < b <= tall, key)
        check(len(bytes.fromhex(crop['sha256_of_grayscale_row_major'])) == 32, key)
    c = d['static_detail']
    bands = c['H51inkRowsInclusive']
    check(z['H51c3'].startswith(c['H51glyphs']) and len(bands) == len(c['H51glyphs']) == 8, 'rows')
    check(c['W93glyphs'] in civil and c['H51c3xyxy'] == d['crops']['H']['xyxy'], 'image')
    gaps = [q[0]-p[1]-1 for p,q in zip(bands,bands[1:])]
    check(gaps[3] == 18 and min(gaps) == 9 and max(gaps) == 49, 'spaces')
    check(bands[0][0] >= c['H51c3xyxy'][1] and bands[-1][1] < c['H51c3xyxy'][3], 'bounds')
    dates = d['calendar']
    for k,body in [('H',h),('W',civil),('SD',w['SD']['reading'])]:
        check([j for j in '年月日時' if j in body] == dates['explicit'][k], k)
    check(set.intersection(*(set(vv) for vv in dates['explicit'].values())) == set(dates['shared']) == set('月日'), 'common')
    check(not dates['textual_selection'] and dates['implementation_unchanged'], 'scope')
    check('年月日時' in d['T']['157R3–4'] and '六爻' in d['T']['164L1–3,164L6–165R1'], 'context')
    check('卷六 終' in d['T']['215R1–4,215L'] and '評註畢' in d['E'], 'extent')
    src, = [i for i in load(1036)['method_matrix'] if i['id'] == 'M13']
    crosswalk = json.loads((DOCS/'MEIHUA-TIME-ANCHOR-METHOD-CROSSWALK-B1040.json').read_bytes())
    dst, = [i for i in crosswalk['method_crosswalk'] if i['id'] == 'M13']
    check('年月日' in src['input'] and '年月日' in dst['finding'], 'prior scope')
    check(dst['selected_casting_time_input'] == [] and dst['mapping_status'] == 'interpretive_calendar_context_only', 'no extra input')
    check(load(853)['model']['opposite'] == 152 and load(854)['model']['opposite'] == 254, 'conditional controls')
    check(not d['ledger']['new_rules'] and not d['ledger']['new_cases'], 'no promotion')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
