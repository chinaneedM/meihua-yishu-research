"""Compare S (capital), C (Qing regional column) and K (Joseon imprint).
Run with --ephemeris to also verify the cached B1151 physical reference.
"""
import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
base = runpy.run_path(str(ROOT / 'scripts/audit-shuntian-joseon-b1154.py'))
model = runpy.run_path(str(ROOT / 'scripts/audit-seasonal-identifiability-b1153.py'))
k = base['base']
YEARS = [1772, 1773, 1774]
DAMAGED = {(1774, '大暑'), (1774, '立秋'), (1774, '处暑')}


def local_rows(correct=True, rerun=False):
    src = json.loads((ROOT / 'docs/JOSEON-ALMANACS-B1151.json').read_text())['data']
    assert src['calendar']['1774'][1].endswith('25戊申丑初三12')
    if correct:
        src['calendar']['1774'][1] = src['calendar']['1774'][1][:-2] + '11'
    return k['derive'](src, rerun=rerun)


def regional(s):
    day, clock, fen = re.fullmatch(r'(\d+)(夜?.[初正][初一二三])(-|\d+)', s).groups()
    assert fen == '-' or 1 <= int(fen) <= 14
    return int(day), clock, None if fen == '-' else int(fen)


def compare(data, correct=True):
    out = []
    local = local_rows(correct)
    for year in YEARS:
        keys = data['tables'][str(year)]
        capital = ' '.join(keys['S']).split()
        col = ' '.join(keys['C']).split()
        here = [r for r in local if r['year'] == year]
        assert len(capital) == len(col) == len(here)
        for i, (s, c, r) in enumerate(zip(capital, col, here)):
            # Parse the quarter of a broken entry without attributing a minute.
            day, gz, tm, printed = base['parse'](s.replace('?', '-'))
            cd, cc, cf = regional(c)
            same = (cd, cc, cf) == (r['day'], r['clock'], r['fen'])
            diff = r['day'] - day
            assert abs(diff) <= 1
            cycle = base['CYCLE']
            assert cycle[(cycle.index(gz) + diff) % 60] == r['gz']
            ct = k['minute'](cc) + (cf or 0)
            kt = k['minute'](r['clock']) + (r['fen'] or 0)
            delta = (cd - day) * 1440 + ct - tm
            qual = 'explicit'
            if (year, r['term']) in DAMAGED:
                qual = 'damaged'
            elif not printed or cf is None:
                qual = 'no_fen'
            interval = [delta - (0 if printed else 14), delta + (0 if cf is not None else 14)]
            out.append(dict(year=year, ordinal=i+1, term=r['term'], S=s, C=c,
                K=str(r['day']) + r['gz'] + r['clock'] + str(r['fen'] or '-'),
                C_eq_K=same, quality=qual, day_step=cd-day,
                hour_step=(tm+60)//120 % 12 != (ct+60)//120 % 12,
                SC=delta if qual == 'explicit' else None, SC_bounds=interval,
                SC_if_zero=None if qual == 'damaged' else delta,
                SK=None if qual != 'explicit' else diff*1440 + kt - tm))
    return out


def recalc(rows):
    full = [r for r in rows if r['fen'] is not None]
    errors = model['evaluate'](full)
    return dict(B1151=k['report'](rows), B1153=model['summarize'](errors),
                folds=[model['summarize'](errors, y) for y in YEARS],
                qingming=[r for r in rows if r['year']==1774 and r['term']=='清明'][0])


def totals(rows):
    return [len(rows)] + [sum(r['quality']==q for r in rows)
                          for q in ('explicit','no_fen','damaged')] + [
        sum(r['hour_step'] for r in rows), sum(r['day_step'] for r in rows)]


def check(d, rerun=False):
    rows = compare(d)
    old = compare(d, False)
    clean = [r for r in rows if r['quality']=='explicit']
    delta = [r for r in old if not r['C_eq_K']]
    exact = [r for r in clean if (r['year'], r['term']) not in
             [(1773, '冬至'), (1774, '清明')]]
    a = recalc(local_rows(True, rerun))
    checks = dict(
        sources=len(d['views'])==15 and len({v['sha256'] for v in d['views']})==15,
        rows=rows==d['rows'] and len(rows)==72,
        only_change=[(r['year'],r['term'],r['SK']) for r in delta]==[(1774,'清明',43)],
        dates_clocks=all(r['C_eq_K'] for r in rows),
        explicit=len(clean)==56 and all(r['SC']==r['SK']==42 for r in clean),
        stricter=len(exact)==54 and all(r['SK']==42 for r in exact),
        robust=all(r['SC_bounds'][0]<=42<=r['SC_bounds'][1] for r in rows),
        missing=all(r['SC_if_zero']==42 for r in rows if r['quality']=='no_fen'),
        damaged=all(r['SC'] is None and r['SC_if_zero'] is None
                    for r in rows if r['quality']=='damaged'),
        annual=[totals([r for r in rows if r['year']==y]) for y in YEARS]
               ==[[24,20,4,0,11,1],[25,21,4,0,10,1],[23,15,5,3,10,0]],
        two_dates=[(r['year'],r['ordinal']) for r in rows if r['day_step']]==[(1772,24),(1773,25)],
        disjoint=not any(r['day_step'] and r['hour_step'] for r in rows),
        same_date=[r['day_step'] for r in rows if (r['year'],r['term']) in
                   [(1773,'大暑'),(1774,'白露')]]==[0,0],
        corrected=a==d['replacement'] and a['B1153']['n']==66,
        autumn=rows[36]['S']=='19丁未申正一2' and rows[36]['C']=='19申正三14',
        last_spring=[base['number'](6,12,day,1) for day in (23,24)]==[[1,2,6],[2,3,1]])
    assert all(checks.values()), checks
    return checks


if __name__ == '__main__':
    payload = json.loads((ROOT / 'docs/THREE-CALENDARS-B1155.json').read_text())
    checks = check(payload['data'], '--ephemeris' in sys.argv)
    assert payload['review']['checks'] == checks
    print('B1155 PASS', len(checks), totals(payload['data']['rows']))
