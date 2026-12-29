"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/WANG-WOOD-SCOPE-AND-COUNTERFACTUAL-READINGS-B1113.json"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


a = read(AUDIT)
idx = {e["id"]: e for e in read("docs/philology/TERM-OCCURRENCE-INDEX-R1.json")["entries"]}
source = {e["id"]: e for e in read("docs/SOURCE-REGISTRY-R1.json")["sources"]}
pages = {(v["witness"], v["pdf_page"]): v for v in a["views"]}
assert len(pages) == len(a["views"])
for (k, n), v in pages.items():
    w = a["witnesses"][k]
    assert v["zero_based"] == n - 1 and 1 <= n <= w["pdf_pages"]
    assert re.fullmatch(r"turn[0-9]+view[0-9]+", v["receipt"])
    assert n in source[w["source"]]["recheck_" + a["batch"]]["pages"]
for entry in a["entries"]:
    ref = idx[entry["id"]]
    assert ref["audit"] == AUDIT and ref["entry_id"] == entry["id"]
    assert ref["term"] == entry["term"] and ref["status"] == entry["status"]
    assert set(entry["support"]) <= source.keys()
    assert entry["limit"] and entry["alternatives"]
fresh = {k for k, v in pages.items() if v["coverage"] == "new_page"}
assert len(fresh) == a["ledger"]["new_page_coverage"]
assert not a["ledger"]["production_software_changed"]
assert a["ledger"]["new_predictive_validation"] == a["ledger"]["new_rules"] == 0

from itertools import product

assert len(pages)==9 and not fresh
assert {("D",40),("W",97),("H2",56),("H2",57)}<=pages.keys()
p=a["grammar"]
assert "".join(p["printed"])=="".join(p["resegmented"])
assert p["printed"][2:4]==["生體之氣","不見震巽"] and p["resegmented"][2]=="生體之氣不見"
assert not a["authorial_punctuation_fixed"]
earlier=read(a["prior"][0])["scopeRows"]
charts=read(a["prior"][2])["calculation"]["charts"]
G="乾兌離震巽坎艮坤"
wood=set("震巽")
# Least significant bit is the lowest line. The ordinals follow the project's 1 to 8 trigram order.
patterns=[7,3,5,1,6,2,4,0]
def name(bits):
    return G[patterns.index(bits&7)]


def calc(top,low,m):
    raw=patterns[low-1]+8*patterns[top-1]
    change=raw^(1<<(m-1))
    lo,hi=name(raw),name(raw>>3)
    inner_lo,inner_hi=name(raw>>1),name(raw>>2)
    if m<=3:
        return hi+lo+inner_hi+inner_lo+name(change)
    return lo+hi+inner_lo+inner_hi+name(change>>3)


all_states={case:calc(*case) for case in product(range(1,9),range(1,9),range(1,7))}
assert len(all_states)==384
def at(total,h):
    return (total-1)%8+1,(total+h-1)%8+1,(total+h-1)%6+1


reachable={at(s,h) for s in range(1,25) for h in range(1,13)}
assert reachable=={r for r in all_states if r[1]%2==r[2]%2}
fixed=[(add,*at(16+add,7)) for add in range(1,25)]
assert len(set(tuple(row[1:]) for row in fixed))==24
f=a["formal"]
fx=[[k,i,j,m,calc(i,j,m)] for k,i,j,m in fixed if calc(i,j,m)[0] in wood]
assert fx==f["fixed_hour"] and [row[0] for row in fx]==[4,5,6,13,20,21]
assert all(set(row[-1][1:])&set("震巽坎") for row in fx)
def select(roles,mask):
    return {g for bit,g in zip((1,2,4,8),roles[1:]) if mask&bit}


def tally(states,mask):
    counts=[0]*4
    for key in states:
        roles=all_states[key]
        if roles[0] in wood:
            seen=select(roles,mask)
            counts[2*bool(seen&wood)+int("坎" in seen)]+=1
    return [mask,*counts]


for i,(key,group) in enumerate([("all",all_states),("arithmetic",reachable)]):
    result=[tally(group,m) for m in range(1,16)]
    assert f[key]==result and [len(group),sum(result[0][1:])]==f["counts"][i]
    assert result[1][3:]==[0,0]
    assert all(not ({all_states[x][0]} & wood) or not (all_states[x][1] in wood and all_states[x][-1] in wood) for x in group)
assert f["counts"][2]==[len(fixed),len(fx)]
for t,options in f["mutual"].items():
    assert {v[2] for (_,_,m),v in all_states.items() if v[0]==t[0] and (m>3)==(t[1]=="下")}==set(options)
    assert not set(options)&wood
assert f["all"][-1]==[15,13,19,40,24] and f["arithmetic"][-1]==[15,7,9,19,13]
house={}
for ix,(n,i,j,m,letters) in enumerate(a["roles"]["houses"]):
    assert calc(i,j,m)==letters
    assert [i,j,m]==charts[ix]["p"]+[charts[ix]["m"]]
    old=earlier[ix]
    assert old["name"]==n
    names="".join(old[k] for k in ["body","use","bodyMutual","useMutual","changedMoving"])
    assert names.translate(str.maketrans("离兑","離兌"))==letters
    house[n]=letters
s=a["scope_tests"]
possible=[m for m in range(1,16) if not select(house["王"],m)&wood]
assert possible==s["wang_lacks_wood"]==[1,2,3]
assert [m for m in possible if "坎" not in select(house["王"],m)]==s["wang_lacks_wood_and_water"]
def keep(masks,n,t):
    return [mask for mask in masks if t in select(house[n],mask)]


possible=keep(possible,"田","坎")
assert possible==s["also_tian_kan"]==[1,3]
possible=keep(possible,"田","兌")
assert possible==s["also_tian_dui"]==[3]
assert keep(possible,"田","離")==s["also_tian_li"]==[]
assert keep(possible,"韩","兌")==s["or_han_dui"]==[]
assert keep([1,2,3],"田","離")==keep([1,2,3],"韩","兌")==[]
assert not any(not set(v)&wood for v in all_states.values() if v[0] in wood)
print("B1113 OK: 384 structures, 192 arithmetic states, 96 wood bodies, no uniform literal scope")
