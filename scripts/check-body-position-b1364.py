"""Only the two original trigrams. Measure changes in relation, not predictive skill."""
from collections import Counter
from pathlib import Path
from itertools import product
import json
import runpy

src = runpy.run_path(str(Path(__file__).with_name("check-house-conditions-b1286.py")))
catalog = {(h,n):(z[:2],t) for h,n,z,t,_ in src["catalog"]()}
elements = dict(zip("乾兑离震巽坎艮坤","金金火木木水土土"))
circle = "木火土金水"
names = ["比和", "体生用", "体克用", "用克体", "用生体"]


def relation(body, use):
    return names[(circle.index(elements[use])-circle.index(elements[body])) % 5]


def row(k):
    (u,l), body = catalog[k]
    assert body == (u if k[1] <= 3 else l)
    use = l if k[1] <= 3 else u
    a,b = relation(body,use), relation(l,u)
    assert (a != b) == (k[1] <= 3 and elements[l] != elements[u])
    return [body, use, a, l, u, b]


def strata(keys):
    totals = Counter()
    transitions = Counter()
    for k in keys:
        (u,l),_ = catalog[k]
        _,_,a,_,_,b = row(k)
        if k[1]>3:
            totals['same_position']+=1
        elif u==l:
            totals['same_trigram']+=1
        elif a==b:
            totals['different_trigrams_equal_element']+=1
        else:
            totals['reversed']+=1
            transitions[a+'→'+b]+=1
    assert sum(totals.values()) == len(keys)
    return dict(size=len(keys), strata=dict(totals), reversals=dict(transitions))


def check():
    pair = {z:h for (h,n),(z,t) in catalog.items()}
    def trig(total):
        return "乾兑离震巽坎艮坤"[(total-1)%8]
    reachable=set()
    for y,m,d,t in product(range(1,13),range(1,13),range(1,31),range(1,13)):
        q = y+m+d
        reachable.add((pair[trig(q)+trig(q+t)], (q+t-1)%6+1))
    assert reachable == {k for k,(z,_) in catalog.items()
                         if (" 乾兑离震巽坎艮坤".index(z[1])-k[1])%2==0}
    full, date = strata(sorted(catalog)), strata(sorted(reachable))
    assert (full['size'],date['size']) == (384,192)
    assert full['strata']==dict(same_position=192,same_trigram=24,
        different_trigrams_equal_element=18,reversed=150)
    assert date['strata']=={k:v//2 for k,v in full['strata'].items()}
    examples = {h+str(n):row((h,n)) for h,n in [('革',1),('姤',5),('乾',2),('履',3)]}
    assert examples['革1']==['兑','离','用克体','离','兑','体克用']
    assert examples['姤5']==['巽','乾','用克体']*2
    return dict(all=full, reachable=date, examples=examples)


if __name__=="__main__":
    print(json.dumps(check(),ensure_ascii=False))
