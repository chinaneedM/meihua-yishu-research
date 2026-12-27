"""Independent numerical verification of the idealized solar-direction phase model.
No ephemeris, divination, historical observations or predictor is implemented.
"""
import math
from collections import Counter, defaultdict
import numpy as np

EPS = math.radians(23.44)
SE = math.sin(EPS)


def solar_vector(i, j, phi_deg, m=12, n=24):
    # Active rotation from ecliptic frame to equatorial frame, then hour-angle
    # rotation. Equatorial vector q at hour angle H is reconstructed using
    # RA from the actual ecliptic-frame rotation, independently of sin(lambda).
    lam = 2 * math.pi * j / n
    H = 2 * math.pi * i / m
    phi = math.radians(phi_deg)
    q = np.array([[1, 0, 0], [0, math.cos(EPS), -SE],
                  [0, SE, math.cos(EPS)]]) @ np.array([math.cos(lam), math.sin(lam), 0.0])
    RA = math.atan2(q[1], q[0])
    sidereal = RA + H
    c, s = math.cos(sidereal), math.sin(sidereal)
    qh = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ q
    # ENU, east = -cos(delta)*sin(H)
    return np.array([qh[1], -math.sin(phi)*qh[0]+math.cos(phi)*qh[2],
                     math.cos(phi)*qh[0]+math.sin(phi)*qh[2]])


def partition(phi):
    out = defaultdict(list)
    for i in range(12):
        for j in range(24):
            p = solar_vector(i, j, phi)
            assert abs(np.linalg.norm(p)-1) < 1e-12
            out[tuple(np.round(p, 10))].append((i, j))
    return list(out.values())

latitudes = [-90, -60, -23.44, 0, 10, 23.44, 35, 66.56, 90]
shift_counts = []
for phi in latitudes:
    groups = partition(phi)
    assert Counter(map(len, groups)) == Counter({1: 24, 2: 132})
    index = {v: k for k, g in enumerate(groups) for v in g}
    for i, j in index:
        assert index[i, j] == index[i, (12-j) % 24]
    good = []
    for a in range(12):
        for b in range(24):
            if all(len({index[(i+a)%12, (j+b)%24] for i, j in g}) == 1 for g in groups):
                good.append((a, b))
    assert set(good) == {(a,b) for a in range(12) for b in (0,12)}
    shift_counts.append(len(good))
    # second observation at a non-half-circle annual offset resolves all cells
    for b in range(24):
        pairs = {(index[i,j], index[i,(j+b)%24]) for i,j in index}
        assert len(pairs) == (156 if b in (0,12) else 288)

# Formula-independent least-squares inverse with normalized declination signal,
# for all integer annual offsets and a fine grid of test phases.
max_recovery_err = 0.0
recoveries = 0
for a in range(1,360):
    if a == 180:
        continue
    t = math.radians(a)
    A = np.array([[1,0],[math.cos(t),math.sin(t)]])
    cond = np.linalg.cond(A)
    assert abs(cond - math.sqrt((1+abs(math.cos(t)))/(1-abs(math.cos(t))))) < 1e-7
    for j in range(0,360,3):
        l = math.radians(j)
        v = np.linalg.solve(A, [math.sin(l), math.sin(l+t)])
        err = np.linalg.norm(v - [math.sin(l),math.cos(l)])
        max_recovery_err = max(max_recovery_err, err)
        recoveries += 1
        assert err < 1e-11

# Each n divisible by 4 has the same four season anchors in this artificial grid.
for n in range(4,97,4):
    ss = Counter(round(math.sin(2*math.pi*j/n),12) for j in range(n))
    assert len(ss) == n//2+1 and Counter(ss.values()) == Counter({1:2,2:n//2-1})

# Exact finite grid, not an actual history of a calendar year.
visited={(k%12,k%24) for k in range(288)}
assert len(visited)==24
assert len({(i-j)%12 for i in range(12) for j in range(24)})==12

print('PASS latitudes',len(latitudes),'shift checks',len(latitudes)*288,'two-view offsets',len(latitudes)*24)
print('GRID joint 288, direction 156, singleton 24, double 132; descending shifts',shift_counts[0], 'non-descending',288-shift_counts[0])
print('INVERSE recoveries',recoveries,'max residual',max_recovery_err)
print('FOUR ANCHORS 24 grids; synchronous orbit 24 of 288')
for a in (1,15,30,45,90,135,165,179):
    x=math.radians(a)
    print('COND',a,math.sqrt((1+abs(math.cos(x)))/(1-abs(math.cos(x)))))
