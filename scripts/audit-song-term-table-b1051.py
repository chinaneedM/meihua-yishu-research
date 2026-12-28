"""Recompute the 24 solar terms without repairing either printed table."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
# Absolute fen from 子正. The second witness differs in five individual fields.
REFERENCE = """冬至 2400 3600 1800 4200
小寒 2419 3581 1790 4210
大寒 2479 3521 1760 4240
立春 2574 3426 1702 4288
雨水 2695 3305 1650 4350
驚蟄 2844 3156 1577 4423
春分 3000 3000 1500 4500
清明 3155 2845 1423 4577
穀雨 3303 2697 1350 4650
立夏 3425 2575 1288 4712
小滿 3520 2480 1240 4760
芒種 3580 2420 1210 4790
夏至 3600 2400 1200 4800
小暑 3580 2420 1210 4790
大暑 3520 2480 1240 4760
立秋 3425 2575 1280 4716
處暑 3303 2697 1350 4650
白露 3155 2845 1423 4577
秋分 3000 3000 1500 4500
寒露 2844 3156 1577 4423
霜降 2698 3302 1650 4350
立冬 2574 3426 1712 4288
小雪 2479 3528 1760 4240
大雪 2419 3581 1790 4210"""


def load(name):
    return json.loads((DOCS / name).read_bytes())


def branch(t):
    return None if t is None else ZHI[((t + 250) // 500) % 12]


def main():
    audit = load('SONG-TERM-TABLE-B1051.json')
    old = load('SONG-WATER-CLOCK-B1050.json')
    sources = {v['id']: v for v in load('SOURCE-REGISTRY-R1.json')['sources']}
    checks = 0

    def check(ok, why):
        nonlocal checks
        if not ok:
            raise ValueError(why)
        checks += 1

    rows = audit['rows']
    check(len(rows) == 24, 'terms')
    for code in ('Q', 'M'):
        w = audit['witnesses'][code]
        meta = sources[w['id']]
        check(w['url'] == meta['url'] and meta['recheck_B1051']['locator'] == w['locator']
              and w['sha256'] == old['witnesses'][code]['sha256'], code)
        pages = range(11, 18) if code == 'Q' else range(37, 40)
        check(list(map(int, w['png_sha256'])) == list(pages)
              and all(len(h) == 64 for h in w['png_sha256'].values()), 'images')
        residuals, annotations, shifts = [], [0, 0], [0, 0]
        for i, (r, record) in enumerate(zip(rows, REFERENCE.splitlines())):
            name, *fields = record.split()
            check(name == r['term'], name)
            box = (i + 3) % 4
            check(r['q_location'] == [11 + (i + 3) // 4, f'{box*2+1}-{box*2+2}']
                  and r['m_location'] == [['37左','38右','38左','39右','39左'][(i+1)//5],
                                          i + 1 if i < 4 else (i-4) % 5 + 1], 'page ' + name)
            day, night, rise, setting = map(int, fields)
            if code == 'M':
                if name == '雨水':
                    day, night = 2698, 3358
                if name == '清明':
                    setting = None
                if name == '穀雨':
                    setting = 4640
                if name == '小暑':
                    day = 3588
            item = r[code]
            values = [list(divmod(v, 60)) for v in (day, night)]
            for t in (rise, setting):
                values.append(['酉正', None, 17] if t is None else
                              [ZHI[t // 500] + '正', *divmod(t % 500, 60)])
            check(values == item['numbers'], code + name)
            delta = [day + night - 6000, None, None]
            if setting is not None:
                delta[1:] = [setting - rise - day, setting + rise - 6000]
                check((setting-250) - (rise-250) - day == delta[1]
                      and (rise-250)+(setting-250)-6000 == delta[2]-500, 'translation')
            residuals.append(delta)
            check(item['residual_fen'] == delta, 'residual ' + name)
            check(item['interval_branch'] == [branch(rise), branch(setting)], 'branch ' + name)
            for n, t in enumerate((rise, setting)):
                annotations[n] += len(item['later_day_ke'][n])
                if t is not None:
                    check(t % 500 != 250, 'exact boundary')
                    shifts[n] += branch(t) != values[n+2][0][0]
        cols = [[x for x in column if x is not None] for column in zip(*residuals)]
        expected = dict(complete=list(map(len, cols)), zero=[v.count(0) for v in cols],
                        outside_rounding=[sum(abs(x) > 1 for x in v) for v in cols],
                        midpoint_if_start=cols[2].count(500), shifts=shifts,
                        available_marks=24 + len(cols[1]), annotation_columns=annotations)
        check(expected == audit['counts'][code], 'summary')
        check(shifts == [11, 11] and annotations == [21, 15], 'counts')
    q = audit['qingming_M_hypotheses']
    check(q['rows'] == [[k, 60*k-61, 60*k-60, branch(4517+60*k)] for k in range(9)]
          and q['transcription_changed'] is False, 'lacuna')
    check([v[0] for v in q['rows'] if abs(v[1]) <= 1 and abs(v[2]) <= 1] == [1], 'unique conditional')
    app = audit['application']
    winter = old['winter']['normalized_from_zi_center_seconds'][0] * 5 // 72
    check(winter == app['winter_sunrise_fen'] and branch(winter) == app['interval_branch']
          and ZHI[winter//500] == app['label_branch'], 'winter')
    totals = [14+ZHI.index(label)+1 for label in (app['label_branch'], app['interval_branch'])]
    check(totals == app['totals'] and [n%6 or 6 for n in totals] == app['lines']
          and app['historical_relabel'] is False, 'application')
    print(f'B1051 {checks} checks passed')
    if checks != audit['verification']['checks']:
        raise ValueError('count')


if __name__ == '__main__':
    main()
