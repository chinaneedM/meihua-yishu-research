"""B974. Collate only identified names in two tables. Do not silently restore text."""
from pathlib import Path
import json
import runpy

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/"docs"
# Shanghai GJ2300805, PDF 89, starting in month eleven to align the two tables.
# Only identified names, omitting illegible marks. This is not a full transcription.
PRINT=[
    "小畜 贲 复 节", "鼎 临 大畜 解", "大有 既济 渐 恒 同人 蛊 咸 泰",
    "大壮 大过 小过 革 无妄 讼 睽 晋", "井 夬 涣 履", "艮 离 乾 巽",
    "旅 困 姤", "家人 遁 萃", "归妹 损 师 比 否 随 未济 益",
    "升 颐 蒙 蹇 中孚 明夷 需 观", "噬嗑 谦 丰 剥", "兑 坤 坎 震",
]


def collate():
    alg=runpy.run_path(str(ROOT/"scripts/audit-month-body-b973.py"))
    table=alg["D"]
    months=alg["M"]
    model=alg["match"]()["fills"]
    def index(rows):
        d={x:m for row,m in zip(rows,months) for x in row.split()}
        assert len(d)==sum(len(row.split()) for row in rows)
        return d
    a,b=index(PRINT),index(table)
    assert len(a)==62 and len(b)==63 and a.keys()|b.keys()==model.keys()
    assert a.keys()-b.keys()=={"小过"} and b.keys()-a.keys()=={"豫","屯"}
    assert all(model[n][-2]==m for n,m in a.items())
    common=a.keys()&b.keys()
    assert len(common)==61 and all(a[n]==b[n] for n in common)
    trace=[]
    for m,src,ref in zip(months,PRINT,table):
        first=ref.split()[0]
        x=[k for k in src.split() if k in common]
        y=[k for k in ref.split() if k in common]
        x.remove(first)
        assert x==y[1:]
        trace.append([m,first,src.split().index(first)+1,x])
    assert sum(len(t[3]) for t in trace)==49
    assert sum(t[2]!=1 for t in trace)==11
    # Dates are from the relevant casting passages. The two month tables are
    # later lookups on the same names, not additional observed dates.
    use=json.loads((DOCS/"SEASONAL-BOXES-AND-DAILY-TERMS-B972.json").read_text(encoding="utf-8"))
    by_name={}
    for m,row in zip((*months,11),use["table"]):
        for word in row.split()[1:]:
            by_name.setdefault(word.strip("@+-"),[]).append(m)
    cases=[]
    for story,input_month,names in (("观梅",12,["革","咸"]),("牡丹",3,["姤","鼎"]),
                                    ("买香",8,["睽","噬嗑","既济","蹇"])):
        cases.append([story,input_month,[[n,b[n],by_name[n]] for n in names]])
    assert cases[-1][2]==[["睽",2,[12]],["噬嗑",9,[10]],["既济",1,[10]],["蹇",8,[11]]]
    assert by_name["小过"]==[12,1] and model["小过"][-2:]==[2,None]
    return dict(trace=trace,shared=len(common),example_projections=cases)


if __name__=="__main__":
    data=json.loads((DOCS/"SHANGYUE-PRINTED-PARALLEL-AND-CASES-B974.json").read_text(encoding="utf-8"))
    assert PRINT==data["identified"] and collate()==data["result"]
    print("B974 PASS 62 + 63, 61 shared, 49 common secondary entries in order, 3 case controls")
