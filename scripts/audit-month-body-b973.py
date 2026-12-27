"""B973. Verify visible memberships without inserting a name into either witness.
Sources are normalized to the same characters used by hexagram-names.mjs.
"""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
D = [
    "复 小畜 贲 节", "临 鼎 大畜 解", "泰 大有 既济 渐 恒 同人 蛊 咸",
    "大壮 大过 革 无妄 讼 睽 晋", "夬 井 涣 履", "乾 艮 离 巽",
    "姤 旅 困 豫", "遁 家人 屯 萃", "否 归妹 损 师 比 随 未济 益",
    "观 升 颐 蒙 蹇 中孚 明夷 需", "剥 噬嗑 谦 丰", "坤 兑 坎 震",
]
# Gujin Tushu Jicheng 466, image 34. The second trigram in a full name is lower.
PALACES = [
    "乾 姤 遁 否 观 剥 晋 大有", "坎 节 屯 既济 革 丰 明夷 师",
    "艮 贲 大畜 损 睽 履 中孚 渐", "震 豫 解 恒 升 井 大过 随",
    "巽 小畜 家人 益 无妄 噬嗑 颐 蛊", "离 旅 鼎 未济 蒙 涣 讼 同人",
    "坤 复 临 泰 大壮 夬 需 比", "兑 困 萃 咸 蹇 谦 小过 归妹",
]
POS = (6,1,2,3,4,5,4,3)
B = "子丑寅卯辰巳午未申酉戌亥"
M = (11,12,1,2,3,4,5,6,7,8,9,10)
TRI = ("111","110","101","100","011","010","001","000")
STAGE = ("本宫","一世","二世","三世","四世","五世","游魂","归魂")
# Difference of corresponding positions, in bottom-to-top order.
INDEX = {"100":1,"110":2,"111":3,"010":3,"011":4,"101":4,"001":5,"000":6}


def lines():
    src = (ROOT/"src/hexagram-names.mjs").read_text(encoding="utf-8")
    def const(k):
        return json.loads(re.search("const "+k+r"=(\[.*?\]);",src)[1])
    names = const("SHORT_NAMES")
    matrix = const("ORDER_BY_LOWER_UPPER")
    ans = {names[n-1]:TRI[i]+TRI[j] for i,row in enumerate(matrix) for j,n in enumerate(row)}
    assert len(ans)==len(set(ans.values()))==64
    return ans


def month(x,pos):
    return M[pos-1 if x[pos-1]=="1" else pos+5]


def exchange(x):
    return x.translate(str.maketrans("01","10"))


def match():
    seq=lines()
    keys={v:k for k,v in seq.items()}
    visible={n:m for m,row in zip(M,D) for n in row.split()}
    assert len(visible)==sum(len(s.split()) for s in D)==63
    assert set(seq)-visible.keys()=={"小过"}
    fills={}
    for row in PALACES:
        names=row.split()
        assert len(names)==8
        pure=names[0]
        x=seq[pure]
        assert x[:3]==x[3:]
        for i,n in enumerate(names):
            if i:
                flip = (i,) if i<6 else ((4,) if i==6 else (1,2,3))
                x="".join(exchange(c) if j in flip else c for j,c in enumerate(x,1))
            assert seq[n]==x and n not in fills
            diff="".join(str(int(a!=b)) for a,b in zip(x[:3],x[3:]))
            pos=POS[i]
            assert INDEX[diff]==pos
            m=month(x,pos)
            fills[n]=[pure,STAGE[i],x,diff,pos,x[pos-1],B[M.index(m)],m,visible.get(n)]
    assert len(fills)==64
    assert all(v[-1] is None or v[-2]==v[-1] for v in fills.values())
    assert fills["小过"] == ["兑","游魂","001100","101",4,"1","卯",2,None]
    links=[]
    for n,m in visible.items():
        opposite=keys[exchange(seq[n])]
        if opposite in visible and M.index(m)<6:
            assert (visible[opposite]-m)%12==6
            links.append([n,opposite])
    assert len(links)==31 and keys[exchange(seq["中孚"])]=="小过"
    counts=Counter(v[-2] for v in fills.values())
    assert [counts[m] for m in M]==[4,4,8,8,4,4]*2
    # Competitive conventions: ignore retreat, reverse polarity, or use only the
    # nuclear hexagram. For the last, record a collision rather than fit a rule.
    variants={}
    for k,poses,invert in [("standard",POS,False),("no_retreat",(6,1,2,3,4,5,6,6),False),
                            ("swapped_returns",(6,1,2,3,4,5,3,4),False),
                            ("swap_polarity",POS,True)]:
        variants[k]=sum(month(exchange(seq[n]) if invert else seq[n],poses[i])==visible[n]
                        for row in PALACES for i,n in enumerate(row.split()) if n in visible)
    def mutual(n):
        x=seq[n]
        return keys[x[1:4]+x[2:5]]
    assert mutual("小畜")==mutual("井")=="睽" and visible["小畜"]!=visible["井"]
    assert variants==dict(standard=63,no_retreat=48,swapped_returns=48,swap_polarity=0)
    return dict(fills=fills,pairs=links,tests=variants,counts=[counts[m] for m in M])


def vs_use_days(fills):
    a=json.loads((ROOT/"docs/SEASONAL-BOXES-AND-DAILY-TERMS-B972.json").read_text(encoding="utf-8"))
    other={}
    for m,row in zip((*M,11),a["table"]):
        for token in row.split()[1:]:
            other.setdefault(token.strip("@+-"),[]).append(m)
    assert len(other)==64
    common=[n for n,v in fills.items() if v[-1] in other[n]]
    heads=[row.split()[0] for row in D]
    assert heads==a["normalized"]["message"] and set(heads)<=set(common)
    return dict(any_same=common, heads=heads, others=[n for n in common if n not in heads],
                different=[n for n,v in fills.items() if v[-1] and n not in common])


if __name__ == "__main__":
    a=json.loads((ROOT/"docs/MONTH-BODY-AND-MISSING-XIAOGUO-B973.json").read_text(encoding="utf-8"))
    r=match()
    assert a["visible"]==D and a["palaces"]==PALACES and a["model"]==r
    assert a["compare"]==vs_use_days(r["fills"])
    print("B973 PASS 63 visible, 1 predicted, 31 pairs, 64 palace positions")
