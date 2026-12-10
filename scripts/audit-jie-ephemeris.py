"""Optional independent audit, not a runtime dependency. Requires separately installed pyswisseph."""
import datetime as dt
import json
from pathlib import Path
import swisseph as swe
data = json.loads((Path(__file__).resolve().parents[1] / 'docs/JIE-PUBLISHED-TIMES-2025-2026.json').read_text(encoding='utf-8'))
diffs = []
for row in data['records']:
    utc = dt.datetime.fromisoformat(row['jst']).astimezone(dt.timezone.utc)
    jd = swe.julday(utc.year, utc.month, utc.day, utc.hour + utc.minute / 60)
    def f(j):
        x, flags = swe.calc_ut(j, swe.SUN, swe.FLG_MOSEPH)
        assert flags & swe.FLG_MOSEPH
        return (x[0] - row['longitude'] + 180) % 360 - 180
    lo, hi = jd - .01, jd + .01
    assert f(lo) < 0 < f(hi)
    for _ in range(45):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    diff = ((lo + hi) / 2 - jd) * 86400
    diffs.append(diff)
    print(row['date'], row['name'], round(diff, 2))
assert len(diffs) == 24
print(json.dumps({'engine': swe.version, 'count': len(diffs), 'maxAbsSeconds': round(max(map(abs, diffs)), 2)}))
