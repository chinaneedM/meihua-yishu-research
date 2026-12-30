"""Compare 72 printed terms. --ephemeris repeats both B1150 calculations."""
import datetime as dt
import json
import re
import runpy
import statistics as stats
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = runpy.run_path(str(ROOT/'scripts/audit-solar-labels-b1150.py'))
CYCLE, KR = BASE['CYCLE'], BASE['KR']
TERMS = '立春 雨水 惊蛰 春分 清明 谷雨 立夏 小满 芒种 夏至 小暑 大暑 立秋 处暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至 小寒 大寒'.split()
YEARS = {
    1772: [29,30,30,29,30,29,29,30,29,30,29,30],
    1773: [29,30,30,29,30,30,29,29,30,29,30,29,30],
    1774: [29,30,29,30,30,29,30,29,30,29,30,29],
}
COLUMNS = ('Beijing.mean','Beijing.apparent','Hanyang.mean','Hanyang.apparent')
NUM = '初一 初二 初三 初四 初五 初六 初七 初八 初九 初十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五 二十六 二十七 二十八 二十九 三十'.split()


def minute(s):
    b, p, k = s.removeprefix('夜')
    return (120*'子丑寅卯辰巳午未申酉戌亥'.index(b) - 60*(p=='初') + 15*'初一二三'.index(k)) % 1440


def derive(data, generate=False, rerun=False):
    all_rows = []
    first = dt.date(1774,2,11)-dt.timedelta(days=738)
    for year, sizes in YEARS.items():
        months = data['calendar'][str(year)]
        assert len(months) == len(sizes)
        index = int(year == 1774)
        for m, (month, size) in enumerate(zip(months,sizes),1):
            for fields in month.split():
                match = re.fullmatch(r'(\d+)(..)(夜?.[初正][初一二三])(-|\d+)', fields)
                d, gz, clock, tail = match.groups()
                date = first+dt.timedelta(days=int(d)-1)
                assert 1 <= int(d) <= size and CYCLE[(date.toordinal()+1721425+49)%60] == gz
                name, target = TERMS[index%24], (315+15*index)%360
                x = len(all_rows)
                if generate:
                    data['physical'].append(BASE['compute'](date,target))
                phys = data['physical'][x]
                if rerun:
                    fresh = BASE['compute'](date,target)
                    assert abs(fresh['ut_jd']-phys['ut_jd']) < 1e-6
                    assert abs(fresh['ae_minus_swe_s']-phys['ae_minus_swe_s']) < .1
                    for site, scales in fresh['minutes_from_local_midnight'].items():
                        for scale,v in scales.items():
                            assert abs(phys['minutes_from_local_midnight'][site][scale]-v) < .01
                f = int(tail) if tail != '-' else None
                assert f is None or 0 < f < 15
                base = minute(clock)
                # Keep date differences. Do not wrap a failed date into a small residual.
                errors = {}
                for col in COLUMNS:
                    city, scale = col.split('.')
                    modern = phys['minutes_from_local_midnight'][city][scale]
                    errors[col] = round(base + (f or 0) - modern, 3)
                a = dict(year=year, month_position=m, day=int(d), gz=gz, clock=clock, fen=f,
                         date=date.isoformat(), term=name, longitude=target, residual=errors)
                if year == 1774:
                    h,g,t = data['diary']['zh'][index-1]
                    line,k,tag,tm = data['diary']['kr'][index-1]
                    assert NUM.index(h)+1 == k == int(d) and g == gz
                    a['han_time'] = t
                    a['kr_gz'] = CYCLE[KR.index(tag)]
                    a['kr_minus_quarter'] = tm-base
                    a['kr_minus_print'] = None if f is None else tm-base-f
                all_rows.append(a)
                index += 1
            first += dt.timedelta(days=size)
    assert first == dt.date(1775,1,31)
    return all_rows


def report(rows):
    def mae(v):
        return round(stats.mean(abs(t) for t in v),3)
    def stats_for(rs):
        return {k:mae([r['residual'][k] for r in rs]) for k in COLUMNS}
    full = [r for r in rows if r['fen'] is not None]
    strong = [r for r in full if (r['year'],r['term']) != (1773,'冬至')]
    out = {'n':len(full),'mae':stats_for(full),'weak_digit_removed':stats_for(strong),
           'if_no_fen_is_zero':stats_for(rows)}
    for y in YEARS:
        out[str(y)] = stats_for([r for r in full if r['year']==y])
    for scale in ('mean','apparent'):
        k = 'Hanyang.'+scale
        shift = stats.median(r['residual'][k] for r in full if r['year']==1772)
        out[scale+'_training_offset'] = round(shift,3)
        out[scale+'_test_mae'] = mae([r['residual'][k]-shift for r in full if r['year']!=1772])
    return out


def cross(rows, diary):
    labels = []
    for year, start in [(1772,0),(1773,24),(1774,49)]:
        rec = diary[str(year)]
        assert len(rec['zh']) == len(rec['kr']) == [24,25,23][year-1772]
        for i,(ch,ko) in enumerate(zip(rec['zh'],rec['kr'])):
            r = rows[start+i]
            assert r['year'] == year
            day, stem, time, *fs = ch
            line, d, tag, stamp = ko[:4]
            fn = '〇 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四'.split()
            fen = fn.index(fs[0]) if fs and fs[0] else None
            full = minute(time)+(fen or 0) if len(time)>=3 else None
            labels.append(dict(term=r['term'],year=year,date=r['date'],
                day_change=NUM.index(day)+1 != r['day'],
                han_sexagenary=stem != r['gz'], han_clock=time != r['clock'],
                han_fen=fen != r['fen'], kr_day=d != r['day'],
                kr_label=tag and tag != KR[CYCLE.index(stem)],
                kr_offset=None if full is None or stamp is None else stamp-full,
                kr_line=line))
    return labels


def split_inputs(rows, data):
    """Test UT projections with fixed sample coding, independently of print times."""
    def branch(t):
        return int((t+60)//120)%12
    def calendar_day(t, early):
        return int((t+(60 if early else 0))//1440)
    events = []
    for row,x in zip(rows,data['physical']):
        sites = x['minutes_from_local_midnight']
        a,b = (sites['Hanyang'][k] for k in ('mean','apparent'))
        city_day = calendar_day(sites['Beijing']['apparent'],False)!=calendar_day(b,False)
        if branch(a)!=branch(b) or city_day:
            events.append([row['date'],row['term'],branch(a)+1,branch(b)+1,
                           calendar_day(b,True)-calendar_day(a,True),city_day])
    return events


def example(rows, data):
    i = next(i for i,r in enumerate(rows) if r['date'] == '1772-05-20')
    r = rows[i]
    assert (r['month_position'],r['day'],r['gz'],r['clock'],r['fen'])==(4,18,'癸未','夜子初初',9)
    clocks = data['physical'][i]['minutes_from_local_midnight']['Hanyang']
    values = []
    for ref in ('mean','apparent'):
        for boundary in (0,23):
            t = clocks[ref]
            hour = int((t+60)//120)%12+1
            day = r['day']+int(boundary==23 and t>=1380)
            a = 5+4+day
            b = a+hour
            values.append([ref,boundary,day,hour,a%8 or 8,b%8 or 8,b%6 or 6])
    return values


def check(data, rerun=False):
    rows = derive(data,rerun=rerun)
    subset = rows[49:]
    labels = cross(rows,data['all_diaries'])
    assert data['diary'] == data['all_diaries']['1774']
    checks = dict(example=example(rows,data)==data['formal_inputs'] and
        [v[-3:] for v in data['formal_inputs']]==[[3,7,3],[3,7,3],[3,4,4],[4,5,5]],
        alignment=not any(l['day_change'] for l in labels),
        heterographs=[l['term'] for l in labels if l['han_sexagenary']]==['立秋'],
        clock_gaps=[l['term'] for l in labels if l['han_clock']]==['小满','冬至'],
        trans_days=[l['term'] for l in labels if l['kr_day']]==['夏至','大雪'],
        split=split_inputs(rows,data)==data['sensitivity'],
        counts=[sum(r['year']==y for r in rows) for y in YEARS] == [24,25,23],
        dates=len(set(r['date'] for r in rows))==len(data['physical'])==72,
        ephemerides=max(abs(p['ae_minus_swe_s']) for p in data['physical']) < 120,
        missing=sum(r['fen'] is None for r in rows)==6,
        night=[r['term'] for r in rows if '夜' in r['clock']]==['小满'],
        hanchanges=[r['term'] for r in subset if r['clock']!=r['han_time']]==['冬至'],
        krchanges=[r['term'] for r in subset if r['gz']!=r['kr_gz']]==['清明'],
        initial=[r['term'] for r in subset if r['kr_minus_quarter']==15]==['春分','立夏','处暑','霜降','小雪'],
        match=sum(r['kr_minus_quarter']==0 for r in subset)==17,
        winter=subset[20]['kr_minus_print']==471,
        exact_report=report(rows)==data['comparison'])
    assert all(checks.values()), checks
    return checks


if __name__ == '__main__':
    data = json.loads((ROOT/'docs/JOSEON-ALMANACS-B1151.json').read_text())['data']
    print(check(data,'--ephemeris' in sys.argv),report(derive(data)))
