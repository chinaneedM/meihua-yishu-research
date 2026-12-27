"""B972. Check the two adjacent diagram pages, then compare two hypotheses.
Normalized names. One tick = 1/80 day. No civil calendar input or prediction.
"""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
# Order within each row follows the Japanese vertical text, starting at winter solstice.
# Prefix @ marks a box, suffixes + and - stand for inner and outer respectively.
ROWS = [
    "十一月冬至より @坎 中孚 复 屯+",
    "十二月 屯- 谦 睽 升 临 小过+",
    "正月 小过- 蒙 益 渐 泰 需+",
    "二月 需- 随 晋 @震 解 大壮 豫+",
    "三月 豫- 讼 蛊 革 夬 旅+",
    "四月 旅- 师 比 小畜 乾 大有+",
    "五月 大有- 家人 井 @离 咸 姤 鼎+",
    "六月 鼎- 丰 涣 履 遁 恒+",
    "七月 恒- 节 同人 损 否 巽+",
    "八月 巽- 萃 大畜 @兑 贲 观 归妹+",
    "九月 归妹- 无妄 明夷 困 剥 艮+",
    "十月 艮- 既济 噬嗑 大过 坤 未济+",
    "十一月冬至前 未济- 蹇 颐",
]
MONTH = "复 临 泰 大壮 夬 乾 姤 遁 否 观 剥 坤".split()
SHORT = "颐 晋 井 大畜".split()
CARDINAL = list("坎震离兑")


def inspect_table():
    rows = [s.split()[1:] for s in ROWS]
    assert len(rows) == 13
    assert all(a[-1].endswith("+") and b[0] == a[-1][:-1]+"-"
               for a, b in zip(rows, rows[1:]))
    assert [r[-2] for r in rows[:-1]] == MONTH
    terms = [x for r in rows for x in r]
    assert len(terms) == len(set(terms)) == 76
    paired = [x[:-1] for x in terms if x.endswith("+")]
    whole = [x for x in terms if not x.startswith("@") and not x.endswith(("+","-"))]
    assert len(whole) == 48 and len(paired) == 12
    ring = [x.strip("@+") for x in terms if not x.endswith("-")]
    raw = (ROOT/"src/hexagram-names.mjs").read_text(encoding="utf-8")
    names = json.loads(re.search(r"const SHORT_NAMES=(\[.*?\]);", raw)[1])
    assert len(set(ring)) == len(ring) == 64 and Counter(ring) == Counter(names)
    at = [ring.index(x) for x in CARDINAL]
    assert at == [0,16,32,48] and [ring[i-1] for i in at] == SHORT
    assert [ring[i+1] for i in at] == ["中孚","解","咸","贲"]
    return dict(ring=ring, inside=paired, full=whole, message=MONTH,
                neighbors=[[ring[i-1],ring[i],ring[i+1]] for i in at])


def test_models(ring):
    # A: only ordinary slots. B: the four marked entries take independent time.
    a,b = [],[]
    starts = {}
    for name in ring:
        length_a = 0 if name in CARDINAL else 487
        length_b = 73 if name in CARDINAL else (414 if name in SHORT else 487)
        starts[name] = [len(a) if length_a else None,len(b)]
        a.extend([name]*length_a)
        b.extend([name]*length_b)
    assert len(a) == len(b) == 29220
    assert [starts[k][1] for k in CARDINAL] == [0,7305,14610,21915]
    assert all(j-i == 73 for i,j in starts.values() if i is not None)
    mismatch = [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    assert mismatch == [i for i in range(29220) if i%487<73]
    assert len(mismatch) == 4380
    assert starts["复"] == [487,560]
    return dict(ticks=len(a), mismatches=len(mismatch), starts=starts,
                tests=[[i,a[i],b[i]] for i in (0,72,73,486,487,559,560,7304,7305,29219)])


if __name__ == "__main__":
    audit=json.loads((ROOT/"docs/SEASONAL-BOXES-AND-DAILY-TERMS-B972.json").read_text(encoding="utf-8"))
    trace=inspect_table()
    assert ROWS==audit["table"] and trace==audit["normalized"]
    assert test_models(trace["ring"])==audit["models"]
    print("B972 PASS: 76 positions, 64 distinct names, 12 joins, 4 neighbors, 29220 ticks")
