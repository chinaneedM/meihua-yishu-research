"""Independent numeric test of a phase-sampling hypothesis, not divination."""
from math import cos, sin, pi, isclose
from itertools import combinations
from collections import Counter

B = '子丑寅卯辰巳午未申酉戌亥'
PAIRS = list(combinations(range(12), 2))
TARGET = {'A': {'子丑','寅亥','卯戌','辰酉','巳申','午未'},
          'B': {'子未','丑午','寅巳','卯辰','申亥','酉戌'},
          'C': {'子午','丑未','寅申','卯酉','辰戌','巳亥'}}

def close(a, b):
    return isclose(a, b, abs_tol=1e-10, rel_tol=0)

def features(i, u, eta=0):
    t = 2*pi*(i+u)/12
    # x=(1+cos(t))/2 for eta=0; v=2 dx/dt. eta tests an even harmonic.
    return (1+(cos(t)+eta*cos(2*t))/(1+abs(eta)))/2, (-sin(t)-2*eta*sin(2*t))/(1+abs(eta))

def classify(p, q):
    x,v=p; y,w=q
    return {'A':close(x,y) and close(v,-w),
            'B':close(x+y,1) and close(v,w),
            'C':close(x+y,1) and close(v,-w)}

def evaluate(u, eta=0):
    out = {k:set() for k in TARGET}
    for i,j in PAIRS:
        for k,on in classify(features(i,u,eta), features(j,u,eta)).items():
            if on: out[k].add(B[i]+B[j])
    return out

for u, expected in [(-.5,(6,6,6,18,6,6,6)),(0,(5,5,6,14,0,0,6)),(.5,(6,6,6,18,0,0,6)),(.25,(0,0,6,6,0,0,6))]:
    s = evaluate(u)
    got = (*[len(s[k]) for k in 'ABC'],len(set.union(*s.values())),*[len(s[k]&TARGET[k]) for k in 'ABC'])
    assert got==expected, (u,got)
    print('offset',u,'counts/union/matches',got, 'pairs',{k:sorted(v) for k,v in s.items()})

# Relative-distance invariance: independent exhaustive orbit construction.
def rot(p,k): return tuple(sorted(((p[0]+k)%12,(p[1]+k)%12)))
remaining=set(PAIRS); orbits=[]
while remaining:
    p=min(remaining); orbit={rot(p,k) for k in range(12)}
    remaining -= orbit; orbits.append(orbit)
assert sorted(map(len,orbits))==[6,12,12,12,12,12]
for d in range(1,7):
    ds={B[i]+B[j] for i,j in PAIRS if min(j-i,12-j+i)==d}
    matches=[len(ds&TARGET[k]) for k in 'ABC']
    assert matches==([2,2,0] if d in [1,3,5] else ([0,0,6] if d==6 else [0,0,0]))
    print('distance',d,len(ds),matches)

# Full profiles: intersect matches at non-degenerate common local phases;
# also compare profiles with time-reversed local coordinate, u -> -u.
common={k:set(B[i]+B[j] for i,j in PAIRS) for k in TARGET}
reverse={k:set(v) for k,v in common.items()}
for n in range(-60,61):
    u=n/120
    for i,j in PAIRS:
        p=B[i]+B[j]
        for k,on in classify(features(i,u),features(j,u)).items():
            if not on: common[k].discard(p)
        for k,on in classify(features(i,u),features(j,-u)).items():
            if not on: reverse[k].discard(p)
assert len(common['A'])==len(common['B'])==0 and common['C']==TARGET['C']
assert len(reverse['A'])==len(reverse['B'])==5 and len(reverse['C'])==0
print('full-profile common/reversed:',{k:len(v) for k,v in common.items()},{k:len(v) for k,v in reverse.items()})

# A second harmonic breaks half-turn antisymmetry without changing the period.
for eta in (.05,.1,.2):
    s=evaluate(-.5,eta)
    assert len(s['A'])==6 and not s['C']
    print('even harmonic',eta,{k:len(v) for k,v in s.items()})
print('PASS')

# Independent proxy: geometrical night fraction with a level horizon.
# v is twice its derivative with respect to annual angle, not clock time.
from math import asin, acos, tan, sqrt, radians
EPS = radians(23.44)
def night_features(i,u,lat):
    theta=2*pi*(i+u)/12
    q=-sin(EPS)*cos(theta)
    p=sin(EPS)*sin(theta)
    delta=asin(q)
    a=-tan(radians(lat))*tan(delta)
    if a >= 1: return 1.0,0.0
    if a <= -1: return 0.0,0.0
    # derivative of a=-tan(phi)*q/sqrt(1-q*q)
    ap=-tan(radians(lat))*p/(1-q*q)**1.5
    return 1-acos(a)/pi, 2*ap/(pi*sqrt(1-a*a))

for lat in [0,10,35,60,75,89,-35]:
    for u in [-.5,0,.5]:
        result={k:set() for k in TARGET}
        for i,j in PAIRS:
            for k,on in classify(night_features(i,u,lat), night_features(j,u,lat)).items():
                if on: result[k].add(B[i]+B[j])
        sizes=tuple(len(result[k]) for k in 'ABC')
        if lat==0: assert sizes==(66,66,66)
        elif abs(lat) <= 60: assert result==evaluate(u)
        else: assert all(evaluate(u)[k] <= result[k] for k in TARGET)
        print('night fraction',lat,u,sizes)
print('NIGHT PASS')
