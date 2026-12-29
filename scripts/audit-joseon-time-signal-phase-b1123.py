from fractions import Fraction

DAY = 86400
H = DAY // 24
K = Fraction(DAY, 100)
POINTS = (1, 3, 5)
TARGET = (0, 0, 1)  # 子、子、丑


def labels(c, delta):
    return tuple(((t + c + H - delta) // (2 * H)) % 12 for t in (-H, 0, H))


def main():
    assert K == 864
    assert K / 6 == 144
    assert Fraction(H, K) == Fraction(25, 6)
    assert H / (K / 6) == 25
    assert tuple((b-a)//2 for a,b in zip(POINTS, POINTS[1:])) == (1,1)
    for c in (Fraction(0), K/2, K):
        assert labels(c, 0) == TARGET
        assert labels(c, H) == (11, 0, 0)
        assert labels(c, c-H) != TARGET
        assert labels(c, c) == TARGET
        assert labels(c, c+1) != TARGET
        # Test every integral second on a whole 24h phase window.
        # Modulo-12 output is periodic; compare one near-zero representative.
        for delta in range(-H*12, H*12):
            assert (labels(c, delta) == TARGET) == (c-H < delta <= c)
    # All integral first-ke offsets, near-boundary phase endpoints.
    for c in range(865):
        for delta in (c-H-1, c-H, c-H+1, c, c+1):
            assert (labels(c, delta) == TARGET) == (c-H < delta <= c)
    assert all(labels(c, -2735) == TARGET for c in range(865))
    assert labels(864, -2736) != TARGET
    assert all(labels(c, 0) == TARGET for c in range(865))
    assert labels(0, 1) != TARGET
    print('B1123 PASS: 100-ke/six divisions; 1443 paired schedule; half-open interval; fixed-offset phase equivalence; shared-offset intersection; no historical precision assumed')

if __name__ == '__main__':
    main()
