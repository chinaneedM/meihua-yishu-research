"""Separate a positional observation from what the commentary actually uses."""
from collections import Counter
from pathlib import Path
import json
import runpy

v = runpy.run_path(str(Path(__file__).with_name('check-body-position-b1364.py')))
row = v['row']
cases = [
    ('观梅','革',1),('牡丹','姤',5),('借物','姤',4),('动静','升',1),
    ('原额','剥',3),('改额','损',5),('老人','姤',4),('少年','贲',5),
    ('牛','师',3),('鸡','小畜',4),('枯枝','睽',4)
]


def check():
    rows = [[label,h,n,*row((h,n))] for label,h,n in cases]
    first = rows[:4]
    assert [r[5] for r in first] == ['用克体']*4
    assert [r[-1] for r in first] == ['体克用','用克体','用克体','体克用']
    assert len({r[1] for r in first}) == 3
    assert rows[2][1:] == rows[6][1:]
    assert rows[4][5] == '比和' and rows[5][5] == '用生体'
    titles = [r for r in rows if r[0] != '改额']
    assert len(titles) == 10 and len({tuple(r[1:3]) for r in titles}) == 9
    assert sum(r[5]=='用克体' for r in titles) == 6
    variants = []
    for tones in [(1,4,3,3,1,1),(1,4,2,2,1,1),(1,3,3,3,1,1)]:
        u,l = sum(tones[:3]),sum(tones[3:])
        p = ' 乾兑离震巽坎艮坤'
        pair = p[u]+p[l]
        k, = [k for k,(z,t) in v['catalog'].items() if z==pair and k[1]==(l+u-1)%6+1]
        variants.append([tones,*k,row(k)[2]])
    assert [r[1:] for r in variants] == [['升',1,'用克体'],['颐',5,'体克用'],['蛊',6,'体克用']]
    return dict(rows=rows,by_title=Counter(r[5] for r in titles),alternate_tones=variants)


if __name__ == '__main__':
    print(json.dumps(check(),ensure_ascii=False))
