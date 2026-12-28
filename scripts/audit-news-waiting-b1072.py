"""Check text boundaries and distinguish hour and role hypotheses."""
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
    d = load(1072)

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
    for n,k in [('m',[6,7,122,123,124]),('W',[113,114,115]),('X',[25,26,27]),('S',[87,88])]:
        check(list(map(int,w[n]['images'])) == k, n)
    r = d['loci']
    for place, phrase in (('m122L12','音信ヲ待人'),('m123R6','爻ヲ占得'),
                          ('m123R7','音信ヲ不寄'),('m123R8','長ノ卦'),
                          ('X25L6','此三卦'),('X25L8','艮ノ卦'),
                          ('X25L9','上卦ヲ為他'),('X26L6','失物'),
                          ('X26L9','難尋覓 合璧曰'),('X26L10','用爻動カザレバ'),
                          ('X26L12','年月日時')):
        check(any(k.startswith(place) and phrase in line for k,line in r.items()), place)
    old = load(1068)['manual']['columns']
    s = d['S']
    check(all(s[k] == old[k] for k in old if k.startswith('S87')), 'message')
    check(all(s[k] == line for k,line in load(1070)['S']['extra'].items()), 'missing')
    check('上卦を消息' in s['S87L6'] and '應爻を失踪者' in s['S87L10'], 'subjects')
    check('用神動かざる' in s['S88R7'], 'moving subject')
    m = d['models']
    t = d['test']
    names = '乾兑离震巽坎艮坤'
    elements = dict(zip(names, '金金火木木水土土'))
    controls = dict(zip('木火土金水','土金水木火'))
    produces = dict(zip('木火土金水','火土金水木'))

    def classify(u, l, j):
        use, body = (elements[l],elements[u]) if j < 4 else (elements[u],elements[l])
        if use == body:
            rel = '比和'
        elif controls[use] == body:
            rel = '用克体'
        elif controls[body] == use:
            rel = '体克用'
        else:
            rel = '用生体' if produces[use] == body else '体生用'
        return rel,m['body'][rel],m['position']['下动' if j < 4 else '上动']

    def cast(a,h):
        return names[(a-1)%8],names[(a+h-1)%8],(a+h-1)%6+1

    def counts(triples):
        c = [0]*4
        for u,l,j in triples:
            _,x,y = classify(u,l,j)
            c[2*(x == '无') + (y == '无')] += 1
        return c

    full = counts(product(names,names,range(1,7)))
    filtered = counts(cast(a,h) for a in range(1,25) for h in range(1,13))
    check(full == t['all_single'] == [153,153,39,39], 'all positions')
    check(filtered == t['conditional'] == [112,113,32,31], 'time filter')
    check([sum(tally[1:3]) for tally in (full,filtered)] == t['opposed'] == [192,145], 'disagree')
    check(sum(full) == 384 and sum(filtered) == 288, 'domains')
    check(all(cast(a,h) == cast(a+24,h) for a,h in product(range(1,25),range(1,13))), 'period')
    for v0,name in zip(t['probe'],['师','谦']):
        a,h = v0['sum'],v0['value']
        check(v0['hour'] == '子丑寅卯辰巳午未申酉戌亥'[h-1] and a == 24, name)
        check(v0['total'] == a+h and v0['name'] == name, name)
        check(cast(a,h) == (v0['upper'],v0['lower'],v0['moving']), name)
        check(classify(*cast(a,h)) == (v0['relation'],v0['A'],v0['B']), name)
    check([(x['A']=='无',x['B']=='无') for x in t['probe']] == [(True,False),(False,True)], 'reversal')
    check(t['observed'] is t['priority'] is d['separation']['时刻输入'] is None, 'no observation')
    check(d['ledger']['new_cases'] == d['ledger']['new_predictive_validation'] == 0, 'scope')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
