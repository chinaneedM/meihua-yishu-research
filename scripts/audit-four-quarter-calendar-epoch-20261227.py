"""Independent integer/rational check of the ideal Four Quarter calendar.
Not an ephemeris, historical calendar reconstruction, or prediction test.
"""
from fractions import Fraction as F
from math import gcd, lcm
from collections import Counter

STEMS='甲乙丙丁戊己庚辛壬癸'
BRANCHES='子丑寅卯辰巳午未申酉戌亥'
names=[STEMS[i%10]+BRANCHES[i%12] for i in range(60)]
# Corrected working reading of the flattened table, 后汉书卷93.
rows='''庚辰 庚子 庚申 甲子
丙申 丙辰 丙子 癸卯
壬子 壬申 壬辰 壬午
戊辰 戊子 戊申 辛酉
甲申 甲辰 甲子 庚子
庚子 庚申 庚辰 己卯
丙辰 丙子 丙申 戊午
壬申 壬辰 壬子 丁酉
戊子 戊申 戊辰 丙子
甲辰 甲子 甲申 乙卯
庚申 庚辰 庚子 甲午
丙子 丙申 丙辰 癸酉
壬辰 壬子 壬申 壬子
戊申 戊辰 戊子 辛卯
甲子 甲申 甲辰 庚午
庚辰 庚子 庚申 己酉
丙申 丙辰 丙子 戊子
壬子 壬申 壬辰 丁卯
戊辰 戊子 戊申 丙午
甲申 甲辰 甲子 乙酉'''.splitlines()
Y=F(1461,4); M=19*Y/235
assert M==F(27759,940)
# Direct search over integer year advances, requiring exact phase closure.
policies=[('annual_and_lunar',1,1,False),('plus_day_phase',1,1,True),('plus_year_branch',12,1,True),('plus_day_branch',1,12,True),('plus_both_branches',12,12,True),('plus_year_ganzhi',60,1,True),('plus_day_ganzhi',1,60,True),('plus_both_ganzhi',60,60,True)]
minima={}
for label,ym,dm,day_phase in policies:
    for n in range(1,4561):
        d=n*Y
        if (d/M).denominator!=1 or n%ym: continue
        if day_phase and (d.denominator!=1 or int(d)%dm): continue
        minima[label]=n;break
assert list(minima.values())==[19,76,228,304,912,1140,1520,4560]
print('MINIMA',minima)
# Verify each corrected textual cell against the reported epoch, 庚辰/甲子.
D=int(76*Y); assert D==27759
pairs=[]
for n,row in enumerate(rows):
    vals=row.split(); assert len(vals)==4
    assert vals[:3]==[names[(16+76*(n+20*j))%60] for j in range(3)]
    assert vals[3]==names[(D*n)%60]
    for j in range(3): pairs.append((vals[j],vals[3]))
assert len(set(pairs))==60
print('TABLE',len(rows)*4,'cells; distinct year/day pairs',len(set(pairs)))
# Explicitly retain the printed pre-correction readings, not independent historical variants.
assert rows[12].split()[1]=='壬子' and rows[15].split()[3]=='己酉'
assert names[(16+76*(12+20))%60]!='壬午' and names[D*15%60]!='乙酉'
# Compare all possible paired residues and a compact inverse, with given epoch.
rel={(76*k%60,D*k%60):k for k in range(60)}
assert len(rel)==60
for y in range(60):
    for d in range(60):
        valid=y%4==0 and d%3==0 and (4*(y//4)-17*(d//3))%5==0
        assert ((y,d) in rel)==valid
        if valid:
            # u mod15, v mod20; reduce shared mod5, then CRT with 3 and 4.
            u=4*(y//4)%15; v=17*(d//3)%20
            k=(u+15*((3*((v-u)//5))%4))%60
            assert k==rel[y,d]
assert Counter(Counter(y for y,d in rel).values())=={4:15}
assert Counter(Counter(d for y,d in rel).values())=={3:20}
print('RESIDUES',len(rel),'of 3600 candidate pairs; 15 year labels, 20 day labels')
# Constant modern mean comparison only: not a long-term ephemeris.
Ynew=F('365.2422'); Mnew=F('29.5306')
for years in [19,76,1520,4560]:
    days=Y*years; months=F(235*years,19)
    a=days-Ynew*years; b=days-Mnew*months
    print('DRIFT',years,float(a),float(b),float(a-b))
print('PASS')
