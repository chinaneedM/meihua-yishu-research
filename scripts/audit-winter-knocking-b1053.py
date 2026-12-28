"""Test interval overlap and two distinct uses of hour numbers."""
from pathlib import Path
from collections import Counter
import json

DOCS = Path(__file__).resolve().parents[1] / 'docs'
TRIGRAMS = ('陽陽陽', '陽陽陰', '陽陰陽', '陽陰陰', '陰陽陽', '陰陽陰', '陰陰陽', '陰陰陰')


def read(n):
    return json.loads(next(DOCS.glob(f'*-B{n}.json')).read_bytes())


def flip(value, place):
    tr = list(TRIGRAMS[value-1])
    tr[place] = '陰' if tr[place] == '陽' else '陽'
    return TRIGRAMS.index(''.join(tr))+1


def main():
    a, old = read(1053), read(960)
    checks = 0

    def check(ok, reason):
        nonlocal checks
        if not ok:
            raise ValueError(reason)
        checks += 1

    blobs = a['sources']['iiif']
    check(sorted(blobs) == ['k12','k13','n11','n12','q12','q13'], 'canvases')
    for key, row in blobs.items():
        check(row == old['image_index'][key], key)
    pdf = a['sources']['wenming']
    check(all(pdf[k] == v for k,v in old['originals']['f10'].items()), 'W')
    check(set(a['readings']) == set('KNQW'), 'witnesses')
    for code, r in a['readings'].items():
        check(r['sequence']+[r['hour']] == [1,5,10] and r['total'] == 16 and r['line'] == 4, code)
        check(r['opening'] == '冬夕酉時' and r['instruction'] == ('勿言' if code == 'W' else '緩言')
              and r['explanation_word'] == ('夕晚' if code == 'W' else '夜晚'), 'time')
        check(r['trigram_counts'] == ([3,2] if code == 'W' else [2,2]), 'counts')
        check((r['narrated_confirmation'] is None) == (code == 'K')
              and r['wood_chopping_confirmed'] is None, 'disclosure')
        check(r['peony_input'] == [6,3,16,4] and r['sunrise_explicit'] is False, 'peony')
    terms = read(1051)['rows']
    other = read(1052)
    shift = other['twilight']['fen_each']
    model = a['interval_model']
    cutoffs = []
    check(len(model['rows']) == 6, 'winter')
    for i,r in enumerate(model['rows']):
        idx = (i-3) % 24
        printed = terms[idx]
        setting = printed['Q']['numbers'][3]
        check(printed['term'] == r['term'] and setting == printed['M']['numbers'][3]
              == other['witness']['rows'][idx]['numbers'][3], 'setting')
        tag,k,f = setting
        val = {'申正': -250, '酉正': 250}[tag]+60*k+f
        cutoffs.append(val+shift)
        check([val,val+shift] == [r['sunset_from_you_start'],r['dusk_from_you_start']], 'boundaries')
        check([v[0] for v in r['segments']] == [-250,0,250], 'windows')
        for start,*lengths in r['segments']:
            counts = Counter((t >= val)+(t >= val+shift) for t in range(start,start+500))
            check([counts[n] for n in range(3)] == lengths and lengths[2] > 0, 'overlap')
    th = model['thresholds']
    check(th['any_overlap_s_strictly_above'] == min(cutoffs)-500 and
          th['all_have_overlap_s_strictly_above'] == max(cutoffs)-500 and
          th['all_wholly_after_s_at_least'] == max(cutoffs), 'strict inequalities')
    for offset in range(-250,251):
        check(all(offset+500>t for t in cutoffs), 'integer phase')
    g = a['cast_grid']
    matrix = {}
    for method,h,total,u,l,line,cu,cl in g['rows']:
        n = (1+5 if method=='sound' else 6+3+16)+h
        check(total == n and u == 1 and l == (5 if method=='sound' else 1+(n-1)%8)
              and line == 1+(n-1)%6, 'casting')
        changed = (flip(u,line-4),l) if line>3 else (u,flip(l,line-1))
        check((cu,cl) == changed, 'changed')
        matrix[method,h] = (total,u,l,line,cu,cl)
    check(set(matrix) == {(m,h) for m in ['sound','calendar'] for h in range(1,13)}
          and len(g['rows']) == 24, 'coverage')
    for meth, name, h in [('sound','knock',10),('calendar','peony',4)]:
        ref = next(r['recomputed'] for r in old['paths'] if r['key'] == name)
        data = matrix[meth,h]
        check(data == (ref['total'],ref['upper'],ref['lower'],ref['moving'],*ref['changed_pair']), name)
        check([i for i in range(1,13) if matrix[meth,i][1:] == data[1:]] == g['full_'+meth], 'joint')
    check([h for h in range(1,13) if matrix['sound',h][3]==4] == g['line_four_sound'], 'hour')
    check([h for h in range(1,13) if matrix['calendar',h][1:3] == (1,5)]
          == g['same_base_calendar'], 'primary')
    check(matrix['sound',11][1:] == matrix['calendar',4][1:] and
          matrix['calendar',4][0]-matrix['sound',11][0] == 12, 'collision')
    print(f'B1053 {checks} checks passed')
    if checks != a['verification']['checks']:
        raise ValueError('count')


if __name__ == '__main__':
    main()
