"""B1254: deduce possible changed lines from the original pair and ONE resulting trigram."""
from pathlib import Path
from collections import Counter
import json
import runpy

ROOT = Path(__file__).resolve().parents[1]


def stats():
    m = runpy.run_path(str(ROOT / 'scripts/audit-month-body-b973.py'))
    tri = dict(zip(m['TRI'], '乾兌離震巽坎艮坤', strict=True))
    element = dict(zip('乾兌離震巽坎艮坤','金金火木木水土土',strict=True))
    counts=Counter()
    resolved=Counter()
    pairs=[]
    for name,x in m['lines']().items():
        groups={g:[] for g in tri.values()}
        for i in range(6):
            y=x[:i]+str(1-int(x[i]))+x[i+1:]
            j=0 if i<3 else 3
            groups[tri[y[j:j+3]]].append(dict(line=i+1,side=j,body=element[tri[x[3-j:6-j]]],
                original=x[1:5],changed=y[1:5],lower=tri[y[1:4]],upper=tri[y[2:5]],full=y))
        for g,entries in groups.items():
            counts[str(len(entries))]+=1
            if len(entries)==2:
                a,b=entries
                for k in a:
                    resolved[k]+=int(a[k]!=b[k])
                d=sum(z!=w for z,w in zip(x[:3],x[3:]))
                assert d in (0,2)
                assert (a['body']==b['body'])==(d==0)
                assert (a['changed']==b['changed'])==([a['line'],b['line']]==[1,6])
                pairs.append([name,g,a['line'],b['line'],d,a['body'],b['body'],a['changed']==b['changed']])
    assert counts=={'0':200,'1':240,'2':72}
    assert sum(int(k)*v for k,v in counts.items())==384
    assert ['讼','兌',1,6,2,'金','水',True] in pairs
    return dict(hist=dict(counts),distinguishable=dict(resolved),pairs=pairs)


if __name__=='__main__':
    out=stats()
    p,=(ROOT/'docs').glob('*-B1254.json')
    assert out==json.loads(p.read_bytes())['data']['enumeration']
    print(out['hist'],out['distinguishable'])
