"""Nine test inputs at the transition into leap month 9, Hong Kong 2014.
Use the clock order verified at B1438-39 and check the combinatorics without a calendar engine.
"""
from itertools import combinations,product

# Values are minutes from midnight. Rounded boundaries are for these samples alone.
SAMPLES=(-57,-45,-30,3,15,30,63,75,90)
MIDNIGHTS=(0,23,8)


def cast(t,j,rule):
    h = 12 if t<MIDNIGHTS[j]-60 else (1 if t<MIDNIGHTS[j]+60 else 2)
    q = 17 if t >= (0,MIDNIGHTS[j],MIDNIGHTS[j]-60,-60)[rule] else 46
    a,b,m=(q-1)%8,(q+h-1)%8,(q+h-1)%6
    value=b*8+a
    return (value,m,value^(1<<(5-m)))


def check():
    outputs=[]
    for part in ((0,1),(2,)):
        groups={}
        for n in range(10):
            for subset in combinations(SAMPLES,n):
                code={tuple(tuple(cast(t,j,r)[k]for k in part)for t in subset)
                      for j,r in product(range(3),range(4))}
                if len(code)==10:
                    groups.setdefault(n,[]).append(subset)
        minimum=min(groups)
        outputs.append([minimum,groups[minimum]])
    return outputs


if __name__=='__main__':
    print(check())
