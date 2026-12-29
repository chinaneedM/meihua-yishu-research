"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/THE-NAMES-OF-MINOR-COLD-AND-RAIN-WATER-B1111.json"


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

from datetime import date

for v in a["views"]:
    assert re.fullmatch("[a-f0-9]{64}",v.get("render_sha256") or v["preview_sha256"])
assert len(pages)==17 and len(fresh)==15 and ('AKS53',3) in pages
assert all(("AKS",n) in pages for n in [3,4,29,30,32])
assert {("ZYF",196),("ZYF",281),("PMO",69),("PMO",321),("KB",39),("SB27",13)} <= pages.keys()
prev,clocks=[read(s) for s in a["prior"][-2:]]
cycle = ["甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12] for i in range(60)]
def shift(x,d):
    return cycle[(cycle.index(x)+d)%60]


c = a["cold"]
assert c["raw"]==prev["raw_exceptions"]["1842"][1]
assert "夏刻寒雪" in c["raw"] and c["reading"]=="小寒" and c["quarter"] is None
assert shift(c["first"],5)==c["day_name"]=="庚辰"
assert shift(c["first"],28)=="癸卯" and shift(c["first"],29)=="甲辰"
b="子丑寅卯辰巳午未申酉戌亥"
def name(day,base):
    return "建除滿平定執破危成收開閉"[(b.index(day)-b.index(base))%12]


for d,line in enumerate(c["daily"]):
    g=shift(c["first"],d)
    assert line==g+name(g[1],c["branches"][d])
    assert (name(g[1],"丑")==line[-1])==(d==5)
assert c["daily"][-2:]==["己卯平","庚辰平"]
s=c["simulation"]
assert s["subtract"]==clocks["offset"]["test_minutes"]==42
for (day,gz,term,h,m),out,(dd,lo,hi) in zip(c["korean"],s["shifted"],s["source_blocks"]):
    assert shift(c["first"],day-1)==gz
    assert list(divmod(day*1440+m-42,1440))==out
    assert out[0]==dd and lo<=out[1]<hi
assert s["shifted"]==[[6,367],[20,1403]]
assert shift("乙未",-1)=="甲午"
u=a["parallel"]
for page,reg,y,g in u["year_heads"]:
    assert ("JQ",page) in pages and 1795+reg==y and cycle[(y-4)%60]==g
e=u["reading_1842"]
assert e["minute_candidates"]==[10,7] and "卯正初刻" in e["cold"]
assert [409-360-t for t in e["minute_candidates"]]==[39,42]
assert 1440+5-(23*60+15+8)==42
assert [shift("甲辰",n-1) for n in [7,6]]==["庚戌","己酉"]
assert e["delta_days"]==[29+6,29+5]
f=u["reading_1866"]
assert [m for _,_,m,_ in f["values"]]==[23*60+38,15*60+31,2*60+3]
assert [m for *_,m in f["values"]]==[r[-2] for r in clocks["cross_calendar"]]
fit=[z for z in range(-1440,1441) if all(block<=m+z<block+15 for _,_,m,block in f["values"])]
assert fit==f["interval"]==[42,43]
assert [m+42 for _,_,m,_ in f["values"]]==f["observed_with_42"]
q=a["spring"]
assert "庚子" in q["raw"][0] and sum("穀雨" in t for t in q["raw"])==2
assert q["first"]==prev["rows"][9][7]=="丁卯"
assert shift(q["first"],3)==shift("甲申",-14)=="庚午"
assert shift("庚子",14)=="甲寅" and shift("庚子",14)!="甲申"
assert shift(q["first"],30+29)==q["third_month_first"]=="丙寅"
assert shift("丙寅",19)=="乙酉"
d0=date.fromisoformat(q["calendar"][0][0])
for (dt,g),(m,day,g2,term) in zip(q["calendar"][1:],q["corrected"]):
    gap=(date.fromisoformat(dt)-d0).days
    assert gap==(59 if m==3 else 0)+day-1
    assert shift("丁卯",gap)==g==g2
assert [row[-1] for row in q["corrected"]]==["立春","雨水","穀雨"]
assert [[d,g,t] for _,d,g,t in q["corrected"][:2]]==[[d,g,t] for d,g,_,t in q["other_almanac"]]
assert a["impact"]==[[1842,5,34],[1926,2,32],[1842,5,35]]
for y,offset,days in a["impact"]:
    points=[(offset,days) if row[0]==y else pair for row,pair in zip(prev["rows"],prev["offsets_from_day_one"])]
    assert [t for t in (28,29,30) if all((delta<=0)==(gap<=t) for delta,gap in points)]==[29,30]
print("B1111 OK: ambiguous quarter retained, seven daily/cycle tests, alternative dates and offsets checked")
