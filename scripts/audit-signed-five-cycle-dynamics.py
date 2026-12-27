"""Research-only finite checks of signed cyclic linear dynamics.
No empirical observations, traditional rule adoption, or product changes.
Run with Python 3 standard library; the lower-dimensional analysis is in the report.
"""
import cmath
import json
import math

TOL = 1e-9
PHI = (1 + math.sqrt(5)) / 2


def matrix(n, a, b, model="repel", reverse=False):
    # S e_j = e_(j+1). K = S^2 (or S^-2 for direction sensitivity).
    step = -2 if reverse else 2
    m = [[0.0 for _ in range(n)] for _ in range(n)]
    for j in range(n):
        m[(j + 1) % n][j] += a
        m[(j + step) % n][j] -= b
        m[j][j] += -a + (b if model == "repel" else -b)
    return m


def modes(n, a, b, model="repel", reverse=False):
    return [a * (z - 1) - b * (z ** (-2 if reverse else 2) - (1 if model == "repel" else -1))
            for z in (cmath.exp(2j * math.pi * k / n) for k in range(n))]


def assert_modes(n, a, b, model, reverse=False):
    m = matrix(n, a, b, model, reverse)
    lam = modes(n, a, b, model, reverse)
    for k, z in enumerate(lam):
        f = [cmath.exp(-2j * math.pi * k * j / n) for j in range(n)]
        for i, row in enumerate(m):
            assert abs(sum(v * x for v, x in zip(row, f)) - z * f[i]) < TOL
    return n * n


def counts(vals):
    return dict(negative=sum(z.real < -TOL for z in vals),
                neutral=sum(abs(z.real) <= TOL for z in vals),
                positive=sum(z.real > TOL for z in vals))


def run():
    lo, hi = PHI ** -2, PHI ** 2
    alpha = 1 - math.cos(2 * math.pi / 5)
    beta = 1 - math.cos(4 * math.pi / 5)
    assert abs(alpha / beta - lo) < TOL and abs(beta / alpha - hi) < TOL
    cases = [0, lo / 2, lo, 1, hi, 3]
    expected = [(4, 0, 0), (4, 0, 0), (2, 2, 0), (2, 0, 2), (0, 2, 2), (0, 0, 4)]
    classifications = []
    components_checked = 0
    for r, target in zip(cases, expected):
        rep = matrix(5, 1, r, "repel")
        opp = matrix(5, 1, r, "oppose")
        for i in range(5):
            assert abs(sum(rep[i])) < TOL
            assert abs(sum(row[i] for row in rep)) < TOL
            for j in range(5):
                assert abs(opp[i][j] - rep[i][j] + (2*r if i == j else 0)) < TOL
        vals = modes(5, 1, r)
        cls = counts(vals[1:])
        assert tuple(cls.values()) == target
        for model in ("repel", "oppose"):
            components_checked += assert_modes(5, 1, r, model)
            components_checked += assert_modes(5, 1, r, model, True)
            assert all(abs(x.real-y.real) < TOL for x, y in zip(modes(5, 1, r, model), modes(5, 1, r, model, True)))
        opposing = counts(modes(5, 1, r, "oppose"))
        assert opposing == (dict(negative=5, neutral=0, positive=0) if r > 0 else dict(negative=4, neutral=1, positive=0))
        classifications.append(dict(r=r, repelling_nonconstant=cls, opposing_all=opposing,
                                    mode_real_parts=[vals[1].real, vals[2].real]))
    assert abs(modes(5, 1, lo)[1].imag) > TOL and abs(modes(5, 1, hi)[2].imag) > TOL
    # Negative edge forbids interpreting the conservative linear model as nonnegative mass transfer.
    assert matrix(5, 1, .5)[2][0] == -.5
    thresholds=[]
    for n in range(3,33):
        threshold = 1 / (4 * math.cos(math.pi/n)**2)
        ratios = []
        for k in range(1,n):
            theta = 2*math.pi*k/n
            denom = 1-math.cos(2*theta)
            if denom > TOL:
                ratios.append((1-math.cos(theta))/denom)
        assert abs(min(ratios)-threshold) < TOL
        for r, want in ((threshold*.9, -1),(threshold,0),(threshold*1.1,1)):
            vals=modes(n,1,r)[1:]
            mx=max(x.real for x in vals)
            assert (mx < -TOL if want==-1 else abs(mx)<=TOL if want==0 else mx>TOL)
            components_checked += assert_modes(n,1,r,"repel")
        thresholds.append(dict(n=n,first_threshold=threshold))
    assert abs(thresholds[2]['first_threshold']-lo) < TOL
    return dict(result="PASS", phi=PHI, critical_ratios=[lo,hi], alpha=alpha,beta=beta,
                cases=classifications, cycle_sizes_checked=[3,32], threshold_rows=thresholds,
                fourier_matrix_vector_components_checked=components_checked,
                negative_transfer_counterexample=dict(state="e_0",target_index=2,derivative=-.5),
                scope="Conditional linear dynamics. Finite numerical checks complement analytic proof; not empirical validation.")

if __name__ == '__main__':
    print(json.dumps(run(),ensure_ascii=False,separators=(',',':')))
