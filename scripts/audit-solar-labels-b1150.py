"""Historical date checks only. Optional --ephemeris adds two modern computations.
Install pyswisseph==2.10.3.2 and astronomy-engine==2.1.19 in an isolated environment.
"""
import datetime as dt
import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'docs/CALENDAR-GYESA-TERMS-B1150.json'
CAL = runpy.run_path(str(ROOT/'scripts/audit-diary-months-b1149.py'))
CYCLE, KR = CAL['CYCLE'], CAL['KR']
LONGITUDES = {'Beijing':116.4, 'Hanyang':126.97}


def compute(date, target):
    """Date is a search seed only. Positive equation of time means apparent ahead."""
    import swisseph as swe
    import astronomy as ae
    import importlib.metadata as meta
    assert meta.version('pyswisseph') == '2.10.3.2' and meta.version('astronomy-engine') == '2.1.19'
    midnight = swe.julday(date.year, date.month, date.day, 0)
    j = swe.solcross_ut(target, midnight-4, swe.FLG_MOSEPH)
    pos, flags = swe.calc_ut(j, swe.SUN, swe.FLG_MOSEPH)
    assert flags & swe.FLG_MOSEPH and abs((pos[0]-target+180) % 360-180) < 1e-5
    # Independent search from a different start and in a wider interval.
    t = ae.SearchSunLongitude(target, ae.Time(midnight-2451545-11), 23)
    assert t and abs(j-midnight) < 4
    minutes = (j-midnight)*1440
    eq = swe.time_equ(j)*1440
    projections = {}
    for name, lon in LONGITUDES.items():
        mean = minutes+lon*4
        projections[name] = dict(mean=round(mean,3), apparent=round(mean+eq,3))
    return dict(ut_jd=round(j,8), deltaT_s=round(86400*swe.deltat(j),2),
                ae_minus_swe_s=round((t.ut+2451545-j)*86400,2),
                equation_min=round(eq,3), minutes_from_local_midnight=projections)


def check(data, physical):
    previous = json.loads(next((ROOT/'docs').glob('CALENDAR-*-B1147.json')).read_text())['comparison']
    start = dt.date(1774,2,11)-dt.timedelta(days=384)
    heads = {}
    for row in previous['month_rows']:
        heads[row['month']] = start
        assert CYCLE[(start.toordinal()+1721425+49)%60] == row['diary_head']
        start += dt.timedelta(days=row['diary_days'])
    def day(m, i):
        return heads[{5:'五',6:'六',10:'十'}[m]]+dt.timedelta(days=i-1)
    def gz(m, i):
        return CYCLE[(day(m,i).toordinal()+1721425+49) % 60]
    errors = []
    count = 0
    for row in data['diaries']:
        m = row['month']
        han, kor = row['han'].split(), row['kor'].split()
        assert [KR[CYCLE.index(h)] for h in han] == kor
        for i,h in enumerate(han,1):
            if h != gz(m,i):
                errors.append([m,i,h,gz(m,i)])
        count += len(han)
    terms = data['terms']
    for r in terms:
        assert day(r['month'],r['day']).isoformat() == r['gregorian']
        assert gz(r['month'],r['day']) == r['sexagenary']
        if physical:
            fresh = compute(dt.date.fromisoformat(r['gregorian']),r['longitude'])
            old = r['physical']
            assert abs(fresh['ut_jd']-old['ut_jd']) < 1e-6
            assert abs(fresh['ae_minus_swe_s']-old['ae_minus_swe_s']) < .1
            for city in LONGITUDES:
                for scale in ['mean','apparent']:
                    assert abs(fresh['minutes_from_local_midnight'][city][scale]-
                               old['minutes_from_local_midnight'][city][scale]) < .01
    checks = dict(cross_year=start==dt.date(1774,2,11), bilingual_days=count==89,
                  anomalies=errors==[[5,21,'乙卯','己卯'],[6,6,'甲子','甲午']],
                  terms=[(r['longitude'],r['day']) for r in terms]==[(90,2),(135,19),(255,24)],
                  neighbors=gz(6,18)=='丙午' and gz(6,19)=='丁未',
                  both_cities=all(0<=v<1440 for r in terms
                                  for site in r['physical']['minutes_from_local_midnight'].values()
                                  for v in site.values()),
                  implementations=all(abs(r['physical']['ae_minus_swe_s']) < 60 for r in terms),
                  month_order=list(heads)[2:5]==['三','闰三','四'])
    assert all(checks.values()), checks
    return checks


if __name__ == '__main__':
    recompute = '--ephemeris' in sys.argv
    print(check(json.loads(DATA.read_text())['data'],recompute),'ephemeris rerun:',recompute)
