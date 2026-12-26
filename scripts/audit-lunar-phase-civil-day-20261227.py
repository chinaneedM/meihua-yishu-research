from datetime import datetime, timedelta, timezone
from collections import Counter
from fractions import Fraction
from math import floor, ceil

new_text='''2026-01-18 19:52
2026-02-17 12:01
2026-03-19 01:23
2026-04-17 11:52
2026-05-16 20:01
2026-06-15 02:54
2026-07-14 09:43
2026-08-12 17:37
2026-09-11 03:27
2026-10-10 15:50
2026-11-09 07:02
2026-12-09 00:52'''
full_text='''2026-02-01 22:09
2026-03-03 11:38
2026-04-02 02:12
2026-05-01 17:23
2026-05-31 08:45
2026-06-29 23:56
2026-07-29 14:36
2026-08-28 04:18
2026-09-26 16:49
2026-10-26 04:12
2026-11-24 14:53
2026-12-24 01:28'''
parse=lambda x:[datetime.fromisoformat(s).replace(tzinfo=timezone.utc) for s in x.splitlines()]
N=parse(new_text);F=parse(full_text);hk=timezone(timedelta(hours=8));L=[x.astimezone(hk) for x in N]
expected=['2026-01-19','2026-02-17','2026-03-19','2026-04-17','2026-05-17','2026-06-15','2026-07-14','2026-08-13','2026-09-11','2026-10-10','2026-11-09','2026-12-09']
assert [str(x.date()) for x in L]==expected
sizes=[];durations=[];full_days=[]
for i,(n,f) in enumerate(zip(L,F)):
    f=f.astimezone(hk);d=(f.date()-n.date()).days+1;full_days.append(d)
    if i<11:
        length=(L[i+1].date()-n.date()).days
        elapsed=(L[i+1]-n).total_seconds()/60
        start=n.hour*60+n.minute
        assert length==(start+int(elapsed))//1440
        assert abs(length-elapsed/1440)<1
        sizes.append(length);durations.append(int(elapsed))
    print(i,n.isoformat(), 'full',f.isoformat(),'lunar day',d)
assert sum(sizes)==(L[-1].date()-L[0].date()).days
print('lengths',sizes,'full counts',Counter(full_days),'UTC date changes',sum(a.date()!=b.date() for a,b in zip(N,L)))
print('actual durations min/max (minutes)',min(durations),max(durations),'elapsed sum',sum(durations),'civil sum',sum(sizes))
# Finite minute-grid model: a fixed 29d12h44m (rounded mean) conjunction interval.
D=1440;P=29*D+12*60+44
# A,t are elapsed minutes since preceding actual conjunction and current civil day fraction.
# Test every preceding conjunction minute, every minute across one lunation (independent integer reference).
# Full 61m pairs can be reduced by choosing a and f: vectorized NumPy independent absolute time model.
import numpy as np
A=np.arange(P,dtype=np.int64); labels=set(); ambiguous=0; nchecks=0
for f in range(D):
    # construct t=f in civil day zero; preceding conjunction at t-A, next at t-A+P
    q=f-A
    reference=1-np.floor_divide(np.where(q+P<D,q+P,q),D)
    calc=np.where(f+P-A<D,1,1+np.floor_divide(A-f+D-1,D))
    assert np.array_equal(reference,calc)
    assert calc.min()==1 and calc.max()<=30
    labels.update(map(int, np.unique(calc)));nchecks+=len(A)
    # Same day 1 before actual next conjunction, large positive age.
    ambiguous+=int(np.count_nonzero(f+P-A<D))
assert labels==set(range(1,31))
print('fixed P minute model',P,'checks',nchecks,'preconjunction day1 states',ambiguous)
assert ambiguous==D*(D-1)//2
# Exact rational periodic constant-month threshold (proof integer day model)
for s in range(1440):
    assert (s+P)//D==(29 if s<D-(P% D) else 30)
print('PASS threshold',D-P%D,'minute-of-day; 29-day starts',D-P%D,'30-day starts',P%D)
# Real data: start with reported September conjunction and approximate the next with a fixed mean.
real=L[9]; approximate=L[8]+timedelta(minutes=P)
assert real.isoformat()=='2026-10-10T23:50:00+08:00'
assert approximate.isoformat()=='2026-10-11T00:11:00+08:00'
assert int((approximate-real).total_seconds()/60)==21
r=lambda x,n:x%n or n
def cast(y,m,d,h):
    s=y+m+d
    return (r(s,8),r(s+h,8),r(s+h,6))
assert cast(7,9,1,7)==(1,8,6) and cast(7,8,30,7)==(5,4,4)
print('REAL vs FIXED MEAN',real.isoformat(),approximate.isoformat(),'charts',cast(7,9,1,7),cast(7,8,30,7))
