"""Check whether the printed antecedents can coexist on actual single-line structures."""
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
    d = load(1070)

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
    check(w['C']['source'] == 'MH-S-2677' and w['C']['record'] == 'CADAL02094335', 'C')
    check(d['ledger']['source_count_after'] == load(1069)['ledger']['source_count_after']+1, 'added')
    check(set(w['C']['images']) == set(['56','57','60','61']), 'four pages')
    c = d['C']['loci']
    check('應動尅世即來' in c['C57R1'] and '若世應俱靜' in c['C57R1'], 'return')
    check('期在〔巳形〕日' in c['C61R2'] and '期在戊己' not in c['C61R2'], 'one slot')
    s = d['S']
    check(s['index_size'] == 73 and s['index_hits'] == [], 'bounded search')
    c = s['context']
    check('速かに' in c['S86R3'] and '歸らず' in c['S86L1'], 'contrast')
    check('天玄賦' in c['S86R6'] and '待人は未だ動' in c['S86L4'], 'subjects')
    check('世爻を自己' in s['extra']['S87L10'] and '應爻を失踪者' in s['extra']['S87L10'], 'new question')
    check('第九章參照' in s['extra']['S88R3'] and '用神動かざる' in s['extra']['S88R7'], 'explicit')
    check(w['S']['images']['88'] == load(986)['witnesses']['s']['images']['88'], 'S88')
    old = load(978)['comparison']['rows']
    calcs = runpy.run_path(str(HERE/'audit-month-body-b973.py'))
    lines = calcs['lines']()
    trx = calcs['TRI']
    layout = runpy.run_path(str(HERE/'audit-household-month-b962.py'))['layout']
    eng = runpy.run_path(str(HERE/'audit-month-branch-b978.py'))
    na = dict(zip(trx, eng['NA']))
    ke = dict(zip('木土水火金','土水火金木'))
    sheng = dict(zip('木火土金水','火土金水木'))
    elem = dict(zip('子丑寅卯辰巳午未申酉戌亥','水土木木土火火土金金土水'))
    tg = '金金火木木水土土'
    rows = []
    for palace in load(973)['palaces']:
        names = palace.split()
        family = tg[trx.index(lines[names[0]][:3])]
        for name,shi in zip(names,[6,1,2,3,4,5,4,3]):
            a,b = lines[name][:3],lines[name][3:]
            z = na[a][:3] + na[b][3:]
            check(z == old[name]['branches'] and shi == old[name]['shi'], name)
            for moving in range(1,7):
                if abs(moving-shi) != 3:
                    continue
                host,guest = z[shi-1],z[moving-1]
                if ke[elem[guest]] != elem[host]:
                    continue
                v0 = layout([trx.index(b)+1,trx.index(a)+1], moving)
                B,U = [tg[v0[label]-1] for label in ['body','use']]
                rel = ('比和' if B == U else '体克用' if ke[B] == U else
                       '用克体' if ke[U] == B else '体生用' if sheng[B] == U else '用生体')
                rows.append([name,shi,host,moving,guest,rel,ke[elem[host]] == family])
    p = d['test']
    check(rows == p['rows'] and len(rows) == p['total'] == 16, 'domain')
    check([r[0] for r in rows if r[6]] == p['self_officer'], 'other condition')
    check(sum(not r[6] for r in rows) == p['remaining'] == 12, 'retained')
    check(Counter(r[5] for r in rows) == p['by_relation'], 'partition')
    check([p['example'],6,'卯',3,'酉','比和',False] in rows, 'Xun')
    check(all(p[k] is None for k in ('actual_chart_in_text','priority','day_selection')), 'no edits')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
