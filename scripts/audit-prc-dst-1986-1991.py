"""Research-only audit of PRC national civil clock changes; no casting rule selection."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, TZPATH
import json

DATES = [(1986,5,4,9,14),(1987,4,12,9,13),(1988,4,17,9,11),
         (1989,4,16,9,17),(1990,4,15,9,16),(1991,4,14,9,15)]
UTC = timezone.utc
STD = timezone(timedelta(hours=8))
DST = timezone(timedelta(hours=9))
ZONE = ZoneInfo('Asia/Shanghai')

def candidates(w):
    out = set()
    for fold in (0, 1):
        u = w.replace(tzinfo=ZONE, fold=fold).astimezone(UTC)
        if u.astimezone(ZONE).replace(tzinfo=None) == w:
            out.add(u)
    return sorted(out)

def branch(t):
    return ((t.hour + 1) // 2) % 12

def late_zi_label(t):
    return t.date() + timedelta(days=t.hour >= 23)

def audit():
    counts = Counter()
    rows = []
    for y, sm, sd, em, ed in DATES:
        start = datetime(y, sm, sd, 2, tzinfo=STD).astimezone(UTC)
        end = datetime(y, em, ed, 2, tzinfo=DST).astimezone(UTC)
        for u, pre, post in ((start, 8, 9), (end, 9, 8)):
            assert (u - timedelta(seconds=1)).astimezone(ZONE).utcoffset() == timedelta(hours=pre)
            assert u.astimezone(ZONE).utcoffset() == timedelta(hours=post)
        for minute in range(-60, 120):
            w = datetime(y, sm, sd, 2) + timedelta(minutes=minute)
            assert len(candidates(w)) == (0 if 0 <= minute < 60 else 1)
            counts['start_labels_checked'] += 1
            w = datetime(y, em, ed, 1) + timedelta(minutes=minute)
            cs = candidates(w)
            assert len(cs) == (2 if 0 <= minute < 60 else 1)
            counts['end_labels_checked'] += 1
            if len(cs) == 2:
                assert cs[1] - cs[0] == timedelta(hours=1)
                assert [branch(u.astimezone(STD)) for u in cs] == [0, 1]
                counts['ambiguous_minute_labels'] += 1
        rows.append(dict(year=y, start_utc=start.isoformat(), end_utc=end.isoformat(),
                         actual_hours=int((end-start).total_seconds()//3600)))
    for minute in range(1440):
        w = datetime(1988, 7, 1) + timedelta(minutes=minute)
        s = w - timedelta(hours=1)
        counts['daily_labels_checked'] += 1
        counts['branch_changed'] += branch(w) != branch(s)
        counts['civil_date_changed'] += w.date() != s.date()
        counts['late_zi_date_changed'] += late_zi_label(w) != late_zi_label(s)
    assert counts == dict(start_labels_checked=1080, end_labels_checked=1080,
                          ambiguous_minute_labels=360, daily_labels_checked=1440,
                          branch_changed=720, civil_date_changed=60, late_zi_date_changed=60)
    assert datetime(1988,4,12,13,30,tzinfo=ZONE).utcoffset()==timedelta(hours=8)
    assert datetime(1992,7,1,12,tzinfo=ZONE).utcoffset()==timedelta(hours=8)
    version = None
    for root in TZPATH:
        p = Path(root) / 'tzdata.zi'
        if p.exists():
            with p.open(encoding='utf-8') as f:
                version = f.readline().strip()
            break
    return dict(tzdata_version=version, zone=ZONE.key, rows=rows, checks=dict(counts),
                scope='conditional minute-grid and database consistency, not historical personal clock compliance or predictive validation', result='PASS')

if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False, separators=(',', ':')))
