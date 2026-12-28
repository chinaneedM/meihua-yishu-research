"""Replay witness-specific corrections without editing historical snapshots."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
AUDIT = json.loads((DOCS / 'OBJECT-TIME-CORRIGENDA-B1054.json').read_bytes())
LEGACY = runpy.run_path(str(ROOT / 'scripts/audit-time-anchor-candidate-b1042.py'))
CODES = ('C05_ANIMAL_BIRTH', 'C06_ANIMAL_PURCHASE', 'C07_HOUSE', 'C08_TREE', 'C09_UTENSIL')


def load(n):
    return json.loads(next(DOCS.glob(f'*-B{n}.json')).read_bytes())


def project(case, witness):
    """One legacy-compatible synthetic projection, not a claim about a recorded case."""
    row = deepcopy(next(v for v in LEGACY['ROWS'] if v['id'] == case))
    fix = next(v for v in AUDIT['witness_inputs'] if v['id'] == case and v['witness'] == witness)
    row.update(input=fix['input'], precision=fix['precision'])
    record = LEGACY['project'](row)
    record['record_id'] = f"MH-OBS-B1054-{witness}-{case.replace('_', '-')}"
    record['time_anchors'][0]['source_ref'] = f"synthetic:B1054:{witness}:{fix['loc']}"
    record['casting_input'].update(mapping_policy_id=f'B1054:{witness}:{case}',
                                   method_version='B1054-projection')
    return record


def grid(s):
    return [[h, (s-1)%8+1, (s+h-1)%8+1, (s+h-1)%6+1] for h in range(13)]


def audit():
    checks = 0

    def check(ok, label):
        nonlocal checks
        if not ok:
            raise ValueError(label)
        checks += 1

    for name, digest in AUDIT['supersedes']['legacy_sha256'].items():
        check(sha256((DOCS / name).read_bytes()).hexdigest() == digest, name)
    check(load(992)['keio']['10R'] == AUDIT['keio']['previous'], 'prior collation')
    ref = {k:v for i in (958,959,960) for k,v in load(i)['image_index'].items()}
    for key,v in AUDIT['sources']['iiif'].items():
        check(v == ref[key], key)
    check(all(AUDIT['sources']['wenming'][k] == v for k,v in load(960)['originals']['f10'].items()), 'W')
    check(len(AUDIT['witness_inputs']) == 20, 'row count')
    original = deepcopy(LEGACY['ROWS'])
    original_map = {r['id']:r for r in original}
    check(original_map[CODES[1]]['precision']=='day' and '初置之时' in
          original_map[CODES[3]]['input'], 'superseded projection')
    for code in 'KNQW':
        fixes = {r['id']:r for r in AUDIT['witness_inputs'] if r['witness'] == code}
        check(set(fixes) == set(CODES), 'coverage')
        expected = ['初生年月日時', '初置買年月日時', '屋宅初創之時', '樹木初植之時', '初置時成器之時']
        if code == 'W':
            expected[1], expected[4] = '初置買之時', '置成之時'
        if code == 'K':
            expected[1] = '初置買年月日〔時〕'
        for idx, case in enumerate(CODES):
            fix = fixes[case]
            check(fix['input'] == expected[idx] and fix['recorded_time'] is None, 'reading')
            check((fix['field_basis']=='enumerated') == (idx==0 or idx==1 and code!='W'),
                  'listed fields')
            check((fix['reading']=='contextual_graph') == (code=='K' and idx==1), 'graph')
            record = project(case,code)
            before = deepcopy(record)
            errors, _ = LEGACY['inspect_record'](record)
            check(not errors and before == record, (case, errors))
            anchor, = record['time_anchors']
            check(anchor['raw_time_text'] == expected[idx] and anchor['precision']=='unknown'
                  and anchor['anchor_type'] == original_map[case]['anchor_type']
                  and anchor['normalized_local_datetime'] is None, 'no fictitious timestamp')
            check(record['casting_input']['selected_time_anchor_ids'] == [anchor['anchor_id']]
                  and record['eligibility']['status'] == 'not_testable'
                  and not record['prediction']['endpoints'] and record['outcome']['observed_at'] is None,
                  'not scorable')
    check(LEGACY['ROWS'] == original, 'no edits')
    data = AUDIT['missing_hour']
    check(data['grid'] == grid(25), 'worked example')
    for s in range(24):
        zero,*rows = grid(s)
        sizes = [len({r[i] for r in rows}) for i in (1,2,3)] + [len({tuple(r[2:]) for r in rows})]
        check(sizes == data['unique'], 'unique counts')
        check([r[0] for r in rows if r[2]==zero[2]] == data['matching_zero_lower'], 'same lower')
        check([r[0] for r in rows if r[3]==zero[3]] == data['matching_zero_line'], 'same line')
        check([r[0] for r in rows if r[2:]==zero[2:]] == data['matching_zero_pair'] == [], 'no joint match')
        check(grid(s+data['residue_period']) == grid(s), 'period')
    if checks != AUDIT['verification']['checks']:
        raise ValueError(f'count {checks}')
    return checks


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--case', choices=CODES)
    parser.add_argument('--witness', choices=list('KNQW'))
    args = parser.parse_args()
    if bool(args.case) != bool(args.witness):
        parser.error('Specify both --case and --witness')
    n = audit()
    if args.case:
        print(json.dumps(project(args.case, args.witness), ensure_ascii=False))
    else:
        print(f'B1054 {n} checks passed')
