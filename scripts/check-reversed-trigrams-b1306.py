"""B1306. Keep the internal orientation of every trigram fixed."""
from pathlib import Path
from runpy import run_path
import json

ROOT = Path(__file__).resolve().parents[1]
M = run_path(str(ROOT/'scripts/check-qian-static-b1282.py'))


def compute():
    names = {w:h for h,w in M['L'].items()}
    def labels(w):
        return ''.join(M['T'][w[i:i+3]] for i in (3,0,2,1))
    label_map={labels(x):x for x in names}
    assert len(label_map)==64
    rows = []
    group = []
    for x,h in names.items():
        a = labels(x)
        target = label_map.get(a[::-1])
        y = x[2:5]+x[1:4]
        assert (target is not None) == (x[:2]==x[4:])
        assert (labels(y)==a[::-1]) == (x[:2]==x[4:])
        assert a == M['trace'](x,0)[0][:4]
        if target is not None:
            assert target==y and y[2:5]+y[1:4]==x
            rows.append([h,x,a,names[target]])
        if set(a)==set('乾兑离巽'):
            group.append([h,a,names[target]])
    assert len(rows)==16
    assert {h for h,x,a,k in rows if h==k}=={'乾','坤','既济','未济'}
    assert {h:k for h,a,k in group}=={'小畜':'革','革':'小畜','履':'鼎','鼎':'履'}
    return dict(reversible=rows,group=group)


if __name__=='__main__':
    d = compute()
    p = ROOT/'docs/REVERSED-TRIGRAM-POSITIONS-B1306.json'
    if p.exists():
        assert json.loads(p.read_text(encoding='utf8'))['data']['results']==d
    print(len(d['reversible']),d['group'])
