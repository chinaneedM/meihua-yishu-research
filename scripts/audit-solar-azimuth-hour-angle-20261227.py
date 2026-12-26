"""Independent bisection and sampled projection checks; no historical parameter fit."""
import math, numpy as np
hist = np.array([[2,2,6,13,14,10,8,10,14,13,6,2],[4,7,9,14,9,7,4,7,9,14,9,7],[8,10,14,13,6,2,2,2,6,13,14,10]])
def edges(phi,delta):
    phi,delta=np.radians([phi,delta])
    def az(x):
        return math.atan2(math.cos(delta)*math.sin(x), math.cos(phi)*math.sin(delta)+math.sin(phi)*math.cos(delta)*math.cos(x))
    def invert(a):
        if a>math.pi: return 2*math.pi-invert(2*math.pi-a)
        lo,hi=0,math.pi
        for _ in range(60):
            mid=(lo+hi)/2
            if az(mid)<a: lo=mid
            else: hi=mid
        return (lo+hi)/2
    e=np.array([invert(math.radians(15+30*j)) for j in range(12)])
    return np.diff(np.r_[e[-1]-2*np.pi,e])*100/(2*np.pi)
for phi in (30,34.6,35,40):
    a=np.array([edges(phi,d) for d in [-23.5,0,23.5]])
    print(phi, np.round(a,2).tolist(), 'RMSE',np.sqrt(np.mean((a-hist)**2)), 'equal',np.sqrt(np.mean((100/12-hist)**2)))
for ph in [25,30,34.6,35,40,50,65,80]:
    for de in [-23.5,-12,0,12,23.5]:
        r=edges(ph,de); q=edges(ph,-de)
        assert abs(sum(r)-100)<1e-9 and np.max(np.abs(r-np.roll(q,6)))<1e-9
a=np.array([edges(35,d) for d in [-23.5,0,23.5]])
ph,de=np.radians([10,23.5])
x=np.linspace(0,2*np.pi,360001)
A=np.degrees(np.arctan2(np.cos(de)*np.sin(x),np.cos(ph)*np.sin(de)+np.sin(ph)*np.cos(de)*np.cos(x)))
mx=np.max(np.abs(A))
assert abs(mx-68.62378477200554)<1e-6
assert len(set((np.floor((A+15)/30).astype(int)%12)))==5
assert sum(t//120 != ((t+60)//120)%12 for t in range(1440))==720
assert abs(np.sqrt(np.mean((a-hist)**2))-.6894205717068256)<1e-10
print('PASS 480 seasonal comparisons, 36 values, tropical 5 bins, max azimuth',mx,'phase 720')
