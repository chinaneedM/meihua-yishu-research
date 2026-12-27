"""Exact rational audit of the recorded Santong calendar, not a real ephemeris."""
from fractions import Fraction as F
from math import gcd, lcm
from collections import Counter

# 27 rows: chapter row, then heaven/earth/human; nine columns. Alpha = 0.
# Wikisource punctuation transcription: retain Gengzi at chapter 57.
TABLE = [[0,57,55,53,51,48,46,44,42],
[40,37,35,33,31,28,26,24,22],[20,17,15,13,11,8,6,4,2],
[39,37,35,33,30,28,26,24,21],[19,17,15,13,10,8,6,4,1],[59,57,55,53,50,48,46,44,41],
[19,17,15,12,10,8,36,3,1],[59,57,55,52,50,48,46,43,41],[39,37,35,32,30,28,26,23,21],
[59,57,54,52,50,48,45,43,41],[39,37,34,32,30,28,25,23,21],[19,17,14,12,10,8,5,3,1],
[39,36,34,32,30,27,25,23,21],[19,16,14,12,10,7,5,3,1],[59,56,54,52,50,47,45,43,41],
[18,16,14,12,9,7,5,3,0],[58,56,54,52,49,47,45,43,40],[38,36,34,32,29,27,25,23,20],
[58,56,54,51,49,47,45,42,40],[38,36,34,31,29,27,25,22,20],[18,16,14,11,9,7,5,2,0],
[38,36,33,31,29,27,24,22,20],[18,16,13,11,9,7,4,2,0],[58,56,53,51,49,47,44,42,40],
[18,15,13,11,9,6,4,2,0],[58,55,53,51,49,46,44,42,40],[38,35,33,31,29,26,24,22,20]]
Y, M = F(562120,1539), F(2392,81)
C = 235*M
assert C == 19*Y == 6939+F(61,81)
assert len(TABLE)==27 and all(len(r)==9 for r in TABLE)
errors=[]
for r in range(9):
    for u in range(3):
        for c in range(9):
            k=81*u+r+9*c
            v=int(k*C)%60
            if TABLE[3*r+u][c]!=v: errors.append((r+1,u+1,c+1,k+1,TABLE[3*r+u][c],v))
assert errors==[(3,1,7,57,36,6)]
# Comparison of explicit constraints, using direct search rather than assuming the historic epoch.
constraints=[(1,1),(12,1),(1,12),(12,12),(60,1),(1,60),(60,60)]
for name,y,m,want in [('Santong',Y,M,[1539,6156,4617,18468,30780,4617,92340]),('Sifen',F(1461,4),F(27759,940),[76,228,304,912,1140,1520,4560])]:
    got=[]
    for a,b in constraints:
        n=next(n for n in range(1,100000) if (n*y/m).denominator==1 and (n*y).denominator==1 and n%a==0 and int(n*y)%b==0)
        got.append(n)
    assert got==want
    print(name,got)
states={(int(k*C)%60,(k*562120)%81):k for k in range(243)}
assert len(states)==243 and (243*C).denominator==1 and int(243*C)%60==0
for d in range(60):
    for f in range(81):
        v=81*d+f
        assert ((d,f) in states)==(v%20==0)
        if v%20==0: assert (80*(v//20))%243==states[d,f]
assert Counter(Counter(d for d,f in states).values())==Counter({4:57,5:3})
# Chronology anchor only: astronomical year numbering (1 BCE = 0).
for year,k in [(-103,0),(-46,3),(-27,4),(11,6)]:
    assert year+103==19*k
    print('anchor',year,k+1,int(k*C)%60,(k*562120)%81)
assert 4617%60==57 and 4617%12==9
print('PASS',243-len(errors),'/243 table cells,',len(states),'of 4860 day/fraction pairs; one-to-one inverse')
