#!/usr/bin/env python3
"""B1118 mechanical discriminator, not health prediction."""
from itertools import product
import json
from pathlib import Path
T={7:"乾",3:"兑",5:"离",1:"震",6:"巽",2:"坎",4:"艮",0:"坤"}
N={n:i+1 for i,n in enumerate("乾兑离震巽坎艮坤")}
rows={}
for u,l,m in product(T,T,range(1,7)):
    a=l|(u<<3); b=a^(1<<(m-1))
    body=T[u if m<=3 else l]; use=T[l if m<=3 else u]
    om=(T[(a>>2)&7],T[(a>>1)&7]); cm=(T[(b>>2)&7],T[(b>>1)&7])
    v=T[(b&7) if m<=3 else (b>>3)]
    rows[T[u]+T[l]+str(m)]=(body,use,om,cm,v,N[T[l]]%2==m%2)
audit=json.loads((Path(__file__).resolve().parents[1]/"docs/ADDITIONAL-FAN-CONDITION-AND-NUCLEAR-PROVENANCE-B1118.json").read_text())
assert len(rows)==384 and sum(z[0]=="乾" for z in rows.values())==48
for mode in ("four","changed","both"):
    eligible=[]
    for key,(body,use,om,cm,v,reachable) in rows.items():
        roles=(use,)+(cm if mode=="changed" else om)+(v,)+(cm if mode=="both" else ())
        if body=="乾" and "离" in roles and not {"坤","艮"}.intersection(roles):
            eligible.append((key,roles,reachable))
    p=dict(n=len(eligible),once=sum(x[1].count("离")==1 for x in eligible),
           twice=sum(x[1].count("离")==2 for x in eligible),reachable=sum(x[2] for x in eligible),
           twice_reachable=sum(x[2] and x[1].count("离")==2 for x in eligible))
    assert p==audit["formal"]["profiles"][mode],(mode,p)
    if mode=="both":
        doubles=[x for x in eligible if x[1].count("离")==2]
        assert all(x[0][-1] in "16" and x[1][1:3]==x[1][4:6] for x in doubles)
        assert {x[0] for x in doubles}=={"乾兑1","乾坎1","巽乾6","坎乾6"}
assert rows["乾坤2"][2]==("巽","艮") and rows["乾坤2"][3]==("巽","离")
assert [rows["乾坤"+str(i)][0] for i in range(1,7)]==["乾"]*3+["坤"]*3
print("B1118 profiles, duplicated nuclear windows and six-line body: PASS")
