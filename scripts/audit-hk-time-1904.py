"""Research-only Hong Kong 1904 time-convention and clock-transition audit.
A: tzdata second-rounded model. B: conditional afternoon time-ball transition.
Neither B nor the uniform label grid asserts historical individual clock compliance.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo, TZPATH
import json

Z = ZoneInfo('Asia/Hong_Kong')
OLD = timezone(timedelta(hours=7, minutes=36, seconds=42))
STD = timezone(timedelta(hours=8))
U = timezone.utc
DAY = datetime(1904, 10, 30)
A = datetime(1904, 10, 29, 17, tzinfo=U)
B = A + timedelta(hours=12)
DELTA = 1398

def physical(w, transition):
    out = []
    for offset, old in ((OLD, True), (STD, False)):
        candidate = w.replace(tzinfo=offset).astimezone(U)
        if (candidate < transition) == old:
            out.append(candidate)
    return out

def branch(t):
    return (t.hour + 1) // 2 % 12

def date_zi(t):
    return t.date() + timedelta(days=t.hour >= 23)

def database(w):
    out = set()
    for f in (0, 1):
        u = w.replace(tzinfo=Z, fold=f).astimezone(U)
        if u.astimezone(Z).replace(tzinfo=None) == w:
            out.add(u)
    return sorted(out)

def audit():
    assert A.astimezone(Z).utcoffset() == timedelta(hours=8)
    assert (A - timedelta(seconds=1)).astimezone(Z).utcoffset() == timedelta(seconds=27402)
    assert Decimal(8*3600) - (Decimal(7*3600+36*60) + Decimal('41.86')) == Decimal('1398.14')
    assert Decimal(8*3600) - (Decimal(7*3600+36*60) + Decimal('41.75')) == Decimal('1398.25')
    counts = Counter()
    first_last = {}
    for sec in range(86400):
        w = DAY + timedelta(seconds=sec)
        a, b = physical(w, A), physical(w, B)
        assert database(w) == a
        assert len(a) <= 1 and len(b) <= 1
        if not a:
            k = 'A_gap_B_valid'
        elif not b:
            k = 'A_valid_B_gap'
        elif a != b:
            k = 'both_valid_different'
            assert b[0] - a[0] == timedelta(seconds=DELTA)
        else:
            k = 'both_valid_same'
        counts[k] += 1
        first_last.setdefault(k, [str(w), str(w)])[1] = str(w)
        shifted = w - timedelta(seconds=DELTA)
        counts['ordinary_day_branch_changed'] += branch(w) != branch(shifted)
        counts['ordinary_day_civil_date_changed'] += w.date() != shifted.date()
        counts['ordinary_day_late_zi_date_changed'] += date_zi(w) != date_zi(shifted)
    assert counts == dict(A_gap_B_valid=1398, A_valid_B_gap=1398,
                          both_valid_different=41802, both_valid_same=41802,
                          ordinary_day_branch_changed=16776,
                          ordinary_day_civil_date_changed=1398,
                          ordinary_day_late_zi_date_changed=1398)
    w = DAY.replace(hour=10, minute=50)
    a, b = physical(w, A)[0], physical(w, B)[0]
    assert a.astimezone(STD).strftime('%H:%M:%S') == '10:50:00'
    assert b.astimezone(STD).strftime('%H:%M:%S') == '11:13:18'
    assert branch(a.astimezone(STD)) == 5 and branch(b.astimezone(STD)) == 6
    version = None
    for root in TZPATH:
        p = Path(root) / 'tzdata.zi'
        if p.is_file():
            with p.open(encoding='utf-8') as f:
                version = f.readline().strip()
            break
    return dict(result='PASS', local_tzdata=version, date='1904-10-30',
                db_transition=A.isoformat(), conditional_transition=B.isoformat(),
                offset_difference_seconds=DELTA, historical_difference_seconds='1398.14',
                clock_labels_checked=86400, counts=dict(counts),
                example={'wall':w.isoformat(),'A_standard':a.astimezone(STD).isoformat(),
                         'B_standard':b.astimezone(STD).isoformat()},
                scope='conditional arithmetic and database behavior only; pre-UTC instants represented on modern civil coordinate for comparison')

if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False, separators=(',', ':')))
