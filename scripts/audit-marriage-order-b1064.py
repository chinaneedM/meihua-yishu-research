"""Compare the clauses before testing which casting functions can retain name order."""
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
    d = load(1064)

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
    older = load(968)['witnesses']['t']['images']
    for n in ('166','178'):
        check(w['T']['images'][n]['sha256'] == older[n]['sha256'], n)
    check(d['new_views'] == ['T167','E60','E61'], 'coverage')
    t = d['text']
    lines = t['T_columns']
    text = ''.join(lines[1:])
    check(lines[0] == '婚姻占第四' and len(text) == 66, 'text length')
    cols = [x for x in load(949)['passages'] if x['topic'] == '婚姻']
    check(len(cols) == 3 and d['via_B949'] == load(1062)['via_B949'], 'prior witnesses')
    for c in cols[:2]:
        check(''.join(y['main_text'] for y in c['body_columns']) == text, c['witness'])
    check('婚吉' in cols[2]['main_text'] and '〔兩短橫記號〕' in cols[2]['main_text'], 'manuscript')
    note = ''.join(t['T_gloss'])
    check('前章人事' in note and '用ヲ婚姻トス' in note, 'reference')
    check('事ノ應' in t['T_ref'] and '云云' in t['E60L5_61R2'], 'heads')
    seq = d['relation_sequence']
    for k, source in [('T',text),('W',t['W66C8_10'])]:
        terms = source.replace('體','体').replace('尅','克')
        found = []
        for i in range(len(terms)):
            for term in ('体克用','用克体','体生用','用生体','比和'):
                if terms.startswith(term,i):
                    found.append(term)
        check(found == seq[k], k)
    check(seq['T_explicit_use_generates_body'] is None and '用生体' not in seq['T'], 'no emendation')
    check('用生体婚易成' in t['H16'] and '用生體。婚易成' in t['W66C8_10'], 'other reading')
    check('用為所婚之家' in t['W66C11_67C1'] and '彼有相就之意' in t['W66C11_67C1'], 'roles')
    r = d['role_test']
    check(len(set(r['shared'])) == 1 and r['joint_possible'], 'event')
    check(r['if_each_body_then_other_moves_toward_self'] == [list('乙甲'),list('甲乙')], 'speaker')
    check(r['if_anchor_A'] == [list('乙甲')]*2, 'fixed')
    p = d['experiment']
    prior = load(1062)
    check(d['via_B1062'] == [x for x in prior['readings'] if x['id'] in ('two','role')], 'two names')
    check(p['date_sum'] == sum(prior['rules_under_test']['base']) and p['hour'] == 7, 'control')
    check(p['actual_order'] is None and p['assign_body_by_surname'] is None, 'unresolved')
    cast = runpy.run_path(str(HERE/'audit-household-month-b962.py'))['cast']

    def both(x,y):
        c = cast(12,x+y)
        return c['primary']+[c['moving']]

    def separate(x,y):
        c = cast(12,x,7+y)
        return c['primary']+[c['moving']]

    for e in p['examples']:
        x,y = e['ordered']
        check(e['total'] == 23+x+y, 'sum')
        check(e['add_both_before_upper'] == both(x,y), 'add')
        check(e['second_after_upper'] == separate(x,y), 'staggered')
    check(p['range'] == [1,48], 'domain')
    symmetric, ordered, unequal = 0,0,0
    for x,y in product(range(1,49),repeat=2):
        symmetric += both(x,y) == both(y,x)
        same = separate(x,y) == separate(y,x)
        if same != ((x-y)%8 == 0):
            raise ValueError((x,y))
        ordered += same
        unequal += same and x != y
    check(p['same_when_swapped'] == dict(add_both_before_upper=symmetric,
          second_after_upper=ordered, distinct_numbers_same_second=unequal), 'swap test')
    check((symmetric, ordered, unequal) == (48**2,8*6**2,8*6*5), 'residues')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
