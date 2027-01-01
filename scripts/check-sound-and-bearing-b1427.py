"""Compare complete casting signatures. No external data required."""
from itertools import product


def signatures(u, b, h, x, y):
    n = x + y
    return [(a % 8, d % 8, total % 6) for a, d, total in (
        (u, b, u+b+h), (x, y, n+h), (n, n+h, n+h), (n, h, n+h))]


def check():
    # u, b: object and bearing. h: hour. x, y: first and second counts.
    counts = [0] * 7
    exact = []
    cases = {'cow': (8, 6, 7), 'hen': (5, 1, 4)}
    hits = {k: [[], [], []] for k in cases}
    for u,b,h,x,y in product(range(1,9),range(1,9),range(1,13),range(1,25),range(1,25)):
        a,p,c,t = signatures(u,b,h,x,y)
        actual = [a==p, a==c, a==t, a==p==c, a==p==t, a==c==t, a==p==c==t]
        line = (x+y-u-b)%6 == 0
        front = (x-u)%8 == 0
        back = (y-b)%8 == 0
        joined = (x+y-u)%8 == 0
        predicted = [
            front and back and line,
            joined and (u+h-b)%8==0 and line,
            joined and (h-b)%8==0 and line,
            front and back and line and b==8 and (u+h)%8==0,
            front and back and line and b==h==8,
            joined and line and u==8 and (h-b)%8==0,
            u==b==h==8 and x%8==y%8==0 and (x+y-16)%24==0]
        assert actual == predicted, (u,b,h,x,y,actual)
        counts = [n+ok for n,ok in zip(counts,actual)]
        if actual[-1]:
            exact.append([u,b,h,x,y])
        for k,case in cases.items():
            if (u,b,h)==case:
                for group,match in zip(hits[k],actual):
                    if match:
                        group.append([x,y])
    assert len(exact)==3 and all(row[1:]==[[],[]] for row in hits.values())
    return dict(test_count=8*8*12*24*24,counts=counts,exact=exact,cases=hits)


if __name__ == '__main__':
    print(check())
