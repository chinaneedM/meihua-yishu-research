"""Check the two Chinese glosses separately from the five rows and sexagenary controls."""
from collections import Counter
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
    d = load(1069)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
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
    check(w['H']['source'] == 'MH-S-2676' and w['G']['source'] == 'MH-S-2629', 'ids')
    check(w['G']['catalog'] == load(973)['witnesses']['G']['catalog'], 'collection')
    check(d['ledger']['source_count_after'] == load(1068)['ledger']['source_count_after']+1, 'new')
    for k,u in [('H','h30'),('H','h32'),('G','gj70')]:
        im = w[k]['images']
        check(im[u]['wh'][0] < im[u+'big']['wh'][0], u)
        check(u+'big' not in d['new_views'], 'scale')
    n = d['same_book']
    c = load(1068)['manual']['columns']
    for k in [k for k in c if k.startswith('S86')]:
        check(n[k] == c[k], k)
    h = d['parallel']
    check('應動尅世即來' in h['H30R1–2'] and '應動剋世即來' in h['G70U13–21'], 'motion')
    check('俱靜' in h['H30R1–2'] and '歸らず' in n['S86L1'] and '待人は未だ動' in n['S86L4'], 'subjects')
    check('〔巳形〕' in h['H32R1–2'] and '己日並' in h['G70D13–19'], 'printed forms')
    check('戊' not in h['H32R1–2']+h['G70D13–19'] and '戊己' in n['S86L10'], 'single/double')
    check(d['comparison']['quote_end'] is None, 'attribution')
    check(any('九四、壬申金' in x for x in n.values()), 'printed discrepancy')
    check(any('九四壬午火' in x and '九五壬申金' in x for x in n.values()), 'ninth chapter')
    stems = '甲乙丙丁戊己庚辛壬癸'
    branches = '子丑寅卯辰巳午未申酉戌亥'
    se = dict(zip(stems,'木木火火土土金金水水'))
    be = dict(zip(branches,'水土木木土火火土金金土水'))
    produces = dict(zip('木火土金水','火土金水木'))
    days = [stems[i%10]+branches[i%12] for i in range(60)]
    check(len(set(days)) == 60, 'cycle')
    combined = Counter()
    strict = Counter()
    check([x['element'] for x in d['time_table']] == list('水火木金土'), 'order')
    for i,row in enumerate(d['time_table'],7):
        e = row['element']
        a,b = row['stem_days'],row['branch_days']
        text = n[f'S86L{i}']
        check(e in text and f'{a}の日、幷に{b}の日' in text, i)
        check(set(a) == {g for g in se if produces[se[g]] == e}, i)
        check(set(b) == {z for z in be if be[z] == e}, i)
        meet = [t for t in days if t[0] in a and t[1] in b]
        union = [t for t in days if t[0] in a or t[1] in b]
        check(meet == row['both'] and len(union) == row['either_count'], i)
        combined.update(union)
        strict.update(meet)
    ctrl = d['algorithm_control']
    check(Counter(combined.values()) == {1:ctrl['either_single_days'],2:ctrl['either_multiple_days']}, 'coverage')
    check(sum(strict.values()) == len(strict) == ctrl['intersection_any_days'] == 12, 'strict')
    check(ctrl['G_if_ji_only'] == dict(either=sum(g=='己' or z in '申酉' for g,z in days),
          both=[g+z for g,z in days if g=='己' and z in '申酉']), 'one stem')
    check(all(ctrl[k] is None for k in ('choice','start','include_start','nearest')), 'selection')
    branches_table = load(978)['comparison']['rows']
    for a in d['line_contrast']:
        for name,field in [('chart','original'),('to','changed')]:
            b = branches_table[a[name]]['branches'][a['move']-1]
            check(a[field][1:] == b+be[b], name)
        check(len({a[k][-1] for k in ['original','changed','trigram','stem']}) == 4, 'separate choices')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
