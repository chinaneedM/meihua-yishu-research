"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/TEN-TIGER-YEARS-AND-MINOR-COLD-ON-DAY-ONE-B1109.json"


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

def gz(i):
    return "甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12]


cycle = [gz(i) for i in range(60)]
def shift(x,d):
    return gz(cycle.index(x)+d)


assert len(pages)==20 and len(fresh)==18
data = {}
mismatch = []
for i,(y,branch,leap,l11,d11,l12,d12,jan,cold,major,spring) in enumerate(a["rows"]):
    assert y==1818+12*i and branch==gz(y-4)
    for j in [0,1]:
        v = pages["ZYF",172+12*i+j]
        assert re.fullmatch("[0-9a-f]{64}",v["render_sha256"])
        if not j:
            assert re.fullmatch("[0-9a-f]{64}",v["heading_sha256"])
    assert l11 in (29,30) and l12 in (29,30)
    assert shift(d11,l11)==d12 and shift(d12,l12)==jan,(y,d11,d12,jan)
    assert cold[0] in (11,12) and spring[0] in (12,1)
    c = cold[1]-1-(l11 if cold[0]==11 else 0)
    s = spring[1]-1+(l12 if spring[0]==1 else 0)
    assert c<major[0]-1<s
    assert shift(d12,c)==cold[2] and shift(d12,major[0]-1)==major[1],y
    if shift(d12,s)!=spring[2]:
        mismatch.append([y,spring[2],shift(d12,s)])
    assert [c,s]==a["offsets_from_day_one"][i]
    data[y]=(c,s,l12)
assert mismatch==[[1926,"庚子","庚午"]]
assert {r[0]:r[2] for r in a["rows"] if r[2]}=={1830:4,1854:7,1890:2,1914:5}
assert "寒雪" in a["raw_exceptions"]["1842"][1] and "廿丑" in a["raw_exceptions"]["1890"][1]
assert "穀雨" in a["raw_exceptions"]["1926"][1]
old = read(a["prior"][-1])
control = read(a["prior"][-2])["historical_control"]
assert old["diagnostic"]["cutoffs"]==[28,29,30]
for y,(_,elapsed,s,l) in zip(a["overlap"],[[control["date"],*control["offsets"],30]]+old["sample"][:3]):
    assert data[y]==(-elapsed,s,l)
k = a["noon"]
assert [y for y,(d,*_) in data.items() if d>0]==k["before"]
assert [y for y,(d,*_) in data.items() if d<0]==k["after_earlier_date"]
assert [y for y,(d,*_) in data.items() if d==0]==k["same_date_after"]==[1866]
assert k["excluded"]==sorted(map(int,a["raw_exceptions"]))
def cuts(drop):
    return [t for t in old["diagnostic"]["cutoffs"]
            if all((s<=t)==(d<=0) for y,(d,s,l) in data.items() if y not in drop)]


assert cuts([])==k["surviving"]==[29,30]
assert cuts(k["excluded"])==k["surviving_without_suspects"]==[29,30]
assert cuts(k["excluded"]+a["overlap"])==[29,30]
clock = a["clock"]
assert a["rows"][4][8:]==[[12,1,"丙戌","丑正初"],[15,"庚子","戌初一"],[12,30,"乙卯","未初二"]]
assert clock["minor_cold_min"]==120 and clock["spring_min"]==810
assert clock["compare_minutes"][0]<clock["minor_cold_min"]<11*60<clock["compare_minutes"][1]<13*60
assert data[1866][1]==clock["day_difference"]==29
assert [29*1440+810-m for m in clock["compare_minutes"]]==clock["elapsed_minutes"]
assert 29*1440<29*1440+810-13*60<29*1440+810-11*60<30*1440
assert clock["elapsed_minutes"][1]==sum(t*u for t,u in zip(clock["elapsed_days_at_noon"],[1440,60,1]))
def three(month):
    return [[(n-1)%8+1,(n+6)%8+1,(n+6)%6+1] for n in [3+month+1+k for k in (4,6,21)]]


assert three(12)==a["houses"]["as_written"]==control["outputs"]
assert three(11)==a["houses"]["pre_term_number_only"] and three(11)!=three(12)
print("B1109 OK: ten pairs, one discordant spring day name, two noon cutoffs survive exclusions")
