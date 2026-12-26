"""Research-only synthetic observations; no empirical Five Phase or casting claim."""
from fractions import Fraction as F
from itertools import combinations
import json


def row(t, p, q):
    return (1-p**t, -(1-q**t))


def det(a, b):
    return a[0]*b[1]-a[1]*b[0]


def y(t, p, q, g, h):
    a, b = row(t, p, q)
    return a*g+b*h


def recover(a, b, u, v):
    d = det(a,b)
    if not d:
        raise ValueError('unidentifiable design')
    return ((b[1]*u-a[1]*v)/d, (a[0]*v-b[0]*u)/d)


def run():
    p, q = F(1,4), F(3,4)
    a, b = row(1,p,q), row(2,p,q)
    assert det(a,b) == (1-p)*(1-q)*(p-q) == F(-3,32)
    params = [(2,1), (4,3)]
    curves = [[y(t,p,q,g,h) for t in range(13)] for g,h in params]
    assert curves[0][1] == F(5,4) and curves[1][1] == F(9,4)
    assert all(recover(a,b,c[1],c[2]) == params[i] for i,c in enumerate(curves))
    assert all(y(t,p,p,*params[0]) == y(t,p,p,*params[1]) for t in range(13))
    pairs = list(combinations(range(1,13), 2))
    scored = [(abs(det(row(i,p,q),row(j,p,q))),i,j) for i,j in pairs]
    best = max(x[0] for x in scored)
    choices = [(i,j) for score,i,j in scored if score == best]
    assert len(pairs)==66
    # Equal noise scale and independent observations are design assumptions, not data.
    near = (F(1,2), F(51,100))
    far = (F(1,4), F(3,4))
    near_d = abs(det(row(1,*near), row(2,*near)))
    far_d = abs(det(row(1,*far), row(2,*far)))
    assert 0 < near_d < far_d
    # Independent reconstruction check over rational retention grid.
    rates = [F(i,10) for i in range(10)]
    checks = 0
    for p0 in rates:
        for q0 in rates:
            a0,b0 = row(1,p0,q0),row(2,p0,q0)
            d=det(a0,b0)
            assert (d == 0) == (p0 == q0)
            assert d == (1-p0)*(1-q0)*(p0-q0)
            for g,h in params:
                if d:
                    assert recover(a0,b0,y(1,p0,q0,g,h),y(2,p0,q0,g,h)) == (g,h)
                else:
                    assert all(y(t,p0,q0,2,1) == y(t,p0,q0,4,3) for t in range(1,13))
                checks+=1
    return {'result':'PASS','p':str(p),'q':str(q),'parameter_sets':params,'curves':[[str(x) for x in c] for c in curves],
            'two_sample_det':str(F(-3,32)), 'sample_pairs_checked':len(pairs),'best_pairs':choices,'best_abs_det':str(best),
            'near_abs_det':str(near_d),'far_abs_det':str(far_d),'far_over_near_det_ratio':str(far_d/near_d),
            'rational_rate_parameter_checks':checks,'scope':'known retention coefficients; step response; exact synthetic output; equal independent noise only for determinant design criterion'}

if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, separators=(',', ':')))
