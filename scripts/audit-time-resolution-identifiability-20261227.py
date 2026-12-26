"""Independent endpoint-integration audit; hypothetical periodic signals, not divination data."""
import math
import numpy as np


def averages(m, k, kind):
    a = np.arange(m) * (2 * math.pi / m)
    b = a + 2 * math.pi / m
    if k == 0:
        return np.ones(m)
    if kind == 'cos':
        return (np.sin(k*b)-np.sin(k*a))/(k*(b-a))
    return (np.cos(k*a)-np.cos(k*b))/(k*(b-a))

for m in (12,24,48,96):
    for K in range(0,m+2):
        mat=np.column_stack([np.ones(m)] + [averages(m,k,s) for k in range(1,K+1) for s in ('cos','sin')])
        assert np.linalg.matrix_rank(mat,tol=1e-9)==min(m,2*K+1),(m,K)
    for k in range(1,2*m+1):
        for kind in ('cos','sin'):
            y=averages(m,k,kind)
            if k%m==0: assert np.max(np.abs(y))<1e-12
            z=averages(2*m,k,kind).reshape(m,2)
            assert np.max(np.abs(y-z.mean(axis=1)))<1e-12
            assert abs(np.mean(z*z)-np.mean(y*y)-np.mean((z-y[:,None])**2))<1e-12
    values=[float(2*np.mean(averages(m,12,s)**2)) for s in ('sin','cos')]
    print(m, 'rank checks', m+2, 'k12 retained',*[round(v,9) for v in values])
print('PASS')
