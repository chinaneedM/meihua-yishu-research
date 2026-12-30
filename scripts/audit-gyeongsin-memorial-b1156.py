"""A single 1800 memorial in parallel witnesses. No inferred time is a reading."""
import json
import runpy
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
old = runpy.run_path(str(ROOT / 'scripts/audit-shuntian-joseon-b1154.py'))
minute = old['base']['minute']


def compute(records):
    pairs = []
    for term, month, ch, kh in records:
        (d, clock, fen), (e, local, f) = ch, kh
        assert 0 <= fen < 15 and 0 <= f < 15
        x = minute(clock)+fen
        y = minute(local)+f
        sc = y + 1440*(e-d) - x
        pairs.append(dict(term=term, qing=x, hyang=y, day_delta=e-d, delta=sc,
                          date_only=clock.removeprefix('夜')[0]==local[0] and d!=e))
    # Assume C-S=42 for the experiment only. For each source assignment,
    # compute the residual K-C needed to account for the memorial's pairs.
    fits = []
    for fields in product('SC', repeat=len(pairs)):
        resid = [p['delta'] - (42 if which=='S' else 0)
                 for p, which in zip(pairs, fields)]
        fits.append(dict(qing=''.join(fields), KC=resid, max_abs=max(map(abs,resid))))
    return dict(pairs=pairs, assignments=fits,
                conditional=[r['qing'] for r in fits if r['max_abs']<=1])


def check(data):
    result = compute(data['records'])
    a = result['pairs']
    b = data['variants']
    clock = old['number']
    checks = dict(
        all_fields=result==data['analysis'] and len(result['assignments'])==8,
        ordered=[r['term'] for r in a]==['小暑','立春','霜降'],
        one_group=[r['delta'] for r in a]==[1,1,42],
        frost=(a[2]['qing'],a[2]['hyang'],a[2]['day_delta'])==(1431,33,1),
        hour=[r['date_only'] for r in a]==[False,False,True],
        samples=b['ILS']==['夜子初','子正'] and b['JWS']==['夜子時','子正']
                and b['web']==['夜子時','字正'],
        no_constant=len(set(r['delta'] for r in a))>1,
        scope=result['conditional']==['CCS'],
        sensitivity=[r['qing'] for r in result['assignments'] if r['max_abs']<=40]==['CCS']
                    and sum(r['max_abs']<=41 for r in result['assignments'])==4,
        no_exact=not any(r['max_abs']==0 for r in result['assignments']),
        number=[clock(9,9,d,1) for d in (6,7)]==[[8,1,1],[1,2,2]],
        distinct_scans=len(set(v['sha256'] for v in data['images']))==3)
    assert all(checks.values()), checks
    return checks


if __name__ == '__main__':
    payload=json.loads((ROOT/'docs/GYEONGSIN-MEMORIAL-B1156.json').read_text())
    assert payload['review']['checks']==check(payload['data'])
    print('B1156 PASS', len(payload['review']['checks']))
