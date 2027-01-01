"""B1246: identify every overlap by the pair of assigned relations."""
from pathlib import Path
import runpy
from collections import Counter
from itertools import combinations

ROOT = Path(__file__).resolve().parents[1]
base = runpy.run_path(str(ROOT/'scripts/check-wealth-day-overlap-b1245.py'))
data, labels = base['data'], base['labels']
NAMES = ('生体','体克用','克体','体生用')


def audit():
    grid = data(1240)['data']['grid']
    proxy = data(155)['branchProxy']
    harms = dict(zip('木火土金水', '金水木火土'))
    child = dict(zip('木火土金水', '火土金水木'))
    counts = Counter()
    pairs = Counter()
    hits = []
    basic, extra = [], []
    for name, line, body, roles, a, b, element in base['structures']():
        c = [g for g in roles if element[g] == harms[element[body]]]
        d = [g for g in roles if element[g] == child[element[body]]]
        groups = [a,b,c,d]
        counts['both_loss'] += int(bool(c and d))
        counts['both_events'] += int(bool((a or b) and (c or d)))
        for key in ['element','w','n']:
            marks = [set().union(*(set(proxy[element[g]] if key == 'element'
                                      else grid[key]['cells'][g][1]) for g in group))
                     for group in groups]
            for i, j in combinations(range(4), 2):
                overlap = marks[i] & marks[j]
                if overlap:
                    assert key == 'n'
                    pairs[NAMES[i]+' / '+NAMES[j]] += 1
            if marks[0] & marks[2]:
                basic.append([name,line,body,''.join(roles),key,labels(marks[0]&marks[2])])
            if marks[2] & marks[3]:
                extra.append([name,line,body,''.join(roles),key,labels(marks[2]&marks[3])])
            gain = marks[0] | marks[1]
            loss = marks[2] | marks[3]
            if gain & loss:
                hits.append([name,line,body,''.join(roles),key,labels(gain & loss)])
    return dict(counts=dict(counts),pairs=dict(pairs),hits=hits,basic=basic,loss_pair=extra)


if __name__ == '__main__':
    r = audit()
    assert r == data(1246)['data']['audit']
    print(r['counts'],r['pairs'],len(r['hits']))
