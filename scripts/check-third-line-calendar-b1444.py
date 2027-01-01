"""Read the four numeric inputs of B1159. Use intrinsic yin/yang of line three."""
from itertools import combinations
import json
from pathlib import Path

def check():
    src=Path(__file__).resolve().parents[1]/'docs'/'CALENDAR-FINGERPRINTS-B1159.json'
    info=json.loads(src.read_text(encoding='utf8'))['data']
    r={}
    masks={}
    targets=list(combinations(range(16),2))
    for row in info['matrix']:
        j=row['id']
        r[j]=[sum(inputs)%2 for inputs in row['inputs']]
        assert r[j]==[lower%2 for upper,lower,moving in row['outputs']]
        masks[j]=sum(1<<i for i,(x,y) in enumerate(targets) if r[j][x]!=r[j][y])
    full=(1<<len(targets))-1

    def cover(chosen):
        result=0
        for i in chosen:
            result|=masks[i]
        return result

    def solve(pool):
        required=[j for j in pool if cover(set(pool)-{j})!=full]
        assert sorted(required)==[8,24,49]
        extra=sorted(set(pool)-set(required))
        assert all(cover(required+[i])!=full for i in extra)
        return sum(cover(required+[a,b])==full for a,b in combinations(extra,2))

    for i,rule in enumerate(info['rule_order']):
        place='S' if r[12][i] else 'K'
        roll=1-r[24][i] if place=='S' else r[8][i]
        month=1-r[33][i]
        day=23+roll if place=='S' else 24
        year=(r[49][i]-day-(1 if month else 12)-1)%2
        assert [place,roll,year,month]==rule
    return [solve(list(masks)),solve([p['id']for p in info['matrix']if p['quality']=='explicit'])]


if __name__=='__main__':
    print(check())
