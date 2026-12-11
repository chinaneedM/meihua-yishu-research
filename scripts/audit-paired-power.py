"""Optional paired research planning only. Requires numpy/scipy; no actual divination data."""
import numpy as np
from scipy.stats import binom, binomtest
N=[100,250,500,1000,2000]
def power(n,q,theta):
    d=np.arange(n+1)
    k=binom.ppf(.025,d,.5).astype(int)
    k=k-(binom.cdf(k,d,.5)>.025+1e-14)
    reject=binom.cdf(k,d,theta)+binom.sf(d-k-1,d,theta)
    return float(binom.pmf(d,n,q)@reject)
checks=0
for d in range(41):
    k=int(binom.ppf(.025,d,.5));k-=binom.cdf(k,d,.5)>.025+1e-14
    for b in range(d+1):
        expected=d>0 and binomtest(b,d,.5).pvalue<=.05
        assert expected==(b<=k or b>=d-k)
        checks+=1
print('threshold checks',checks)
for q,theta in [(.1,.7),(.2,.65),(.2,.75),(.4,.6)]:
    print(q,theta,round(q*(2*theta-1),5),[round(power(n,q,theta),6) for n in N], 'null',[round(power(n,q,.5),6) for n in N])
