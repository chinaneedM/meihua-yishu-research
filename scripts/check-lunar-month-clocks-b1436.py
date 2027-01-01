"""Lunar month 1, 2024 at Hong Kong Observatory. Compare signatures, not forecasts."""
from datetime import date, timedelta
from itertools import product, combinations
from pathlib import Path
import runpy

solar = runpy.run_path(str(Path(__file__).with_name('check-hong-kong-solar-order-b1407.py')))
pairs = list(combinations(range(4),2))


def outcome(a,b,n):
    return ((a-1)%8, (b-1)%8, (n-1)%6, n)


def check():
    offsets = []
    matches = [0]*6
    equal = [0]*6
    for day,h in product(range(1,30),range(2,13)):
        actual = date(2024,2,10)+timedelta(days=day-1)
        t = ((2*h-3)*60+30)*60
        shift = (actual-date(2019,2,4)).days*86400
        c = [v-shift for v in solar['clocks'](t+shift)]
        assert [int((x+3600)//7200)+1 for x in c]==[h,h,h-1]
        offsets.append(round(t-c[2],3))
        q=5+1+day
        for u,b in product(range(1,9),repeat=2):
            casts = [outcome(q,q+i,q+i) for i in (h,h-1)]
            casts.extend(outcome(u,b,u+b+i) for i in (h,h-1))
            assert len(set(x[:3] for x in casts))>=3
            for p,(i,j) in enumerate(pairs):
                matches[p]+=casts[i][:3]==casts[j][:3]
                equal[p]+=casts[i]==casts[j]
    return dict(days=29,times=len(offsets),range_seconds=[min(offsets),max(offsets)],
                same_cast=matches,same_raw=equal)


if __name__=='__main__':
    print(check())
