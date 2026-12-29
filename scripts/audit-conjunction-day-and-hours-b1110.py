"""Check witness bindings and deliberately limited semantic contrasts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = "docs/THE-NEW-MOON-DAY-AND-THE-INSTANT-OF-CONJUNCTION-B1110.json"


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

from datetime import datetime,timedelta

for v in a["views"]:
    assert re.fullmatch("[a-f0-9]{64}",v.get("render_sha256") or v["preview_sha256"])
    if "preview_url" in v:
        assert "/page%d-%dpx-" % (v["pdf_page"],v["preview_width"]) in v["preview_url"]
assert len(pages)==17 and len(fresh)==16
assert all(("LC8",n) in pages for n in [3,27,31,38,41])
assert all(("KR",n) in pages for n in [3,4,25,27,29,30])
assert all(("PMO",n) in pages for n in [1,2,140,141])
prev = read(a["prior"][-1])
assert prev["rows"][4][6:8]==["丙戌","丙辰"] and prev["noon"]["same_date_after"]==[1866]
d = a["diary"]
assert [row[2] for row in d]==["丙辰","丙戌","庚子","乙卯","丙辰"]
assert [row[5] for row in d]==[15*60+32,2*60+18,19*60+34,13*60+52,None]
assert [d[i][5]-row[-1] for i,row in enumerate(a["two_almanacs"],1)]==[18,19,22]
for l,r in zip(prev["rows"][4][8:],a["two_almanacs"]):
    assert l[-2:]==r[:2]
r=a["reconstruction"]
instants=[]
diff=[]
for year,s,md,iso,pmo in r["rows"]:
    day,minute=divmod(md,1441)
    assert 0<=minute<1440
    dt = datetime(year-3502,12,31)+timedelta(days=day,minutes=minute)
    assert dt.isoformat(timespec="minutes")==iso
    instants.append(dt)
    if s=="合朔":
        assert dt.date().isoformat()==pmo
    else:
        diff.append((dt-datetime.fromisoformat(pmo))//timedelta(minutes=1))
assert diff==r["modern_minus_institution_min"]==[0,0,0,-1,0]
assert [(instants[i]-instants[j])//timedelta(minutes=1) for i,j in [(1,0),(3,2),(4,5)]]==r["term_minus_conjunction"]==[268,99,-389]
assert (instants[7].date()-instants[5].date()).days==29
assert (instants[8].date()-instants[5].date()).days==30
q = a["time_probe"]
for minute,after_term,after_phase,label in q["snapshots"]:
    t = datetime.fromisoformat(q["date"])+timedelta(minutes=minute)
    assert (t>=instants[4])==after_term and (t>=instants[5])==after_phase
    assert t.date()==instants[5].date() and label==[12,1]
assert instants[5].hour<11 and max(d[1][-1],a["cross_calendar"][2][-2]+14)<11*60
c = a["cross_calendar"]
assert [r[4] for r in c]==["酉正","未初","辰正"]
assert [(r[6],r[7]) for r in c]==[(2,"丁亥"),(1,"丙辰"),(1,"丙戌")]
assert [r[-2:] for r in c]==[[1440+15,23*60+30],[16*60,15*60+30],[2*60+45,2*60]]
assert 19*60<=c[0][-2] and 14*60<c[1][-2] and c[2][-2]+15<8*60
off=a["offset"]
gaps=[r[-2]-r[-1] for r in c]
assert gaps==off["delta_of_blocks"]==[45,30,45]
def possible(gap,correction):
    return [m for m in range(15) if 0<=correction+m-gap<15]


allowed=[n for n in range(-1440,1441) if all(possible(g,n) for g in gaps)]
assert [min(allowed),max(allowed)]==off["admissible_under_truncation"]==[31,44]
assert len(allowed)==14 and off["test_minutes"]==42
for g,bounds in zip(gaps,off["remainder_bounds_in_first_clock"]):
    w=possible(g,42)
    assert [min(w),max(w)]==bounds
branches="子丑寅卯辰巳午未申酉戌亥"
def label(day,base):
    return "建除滿平定執破危成收開閉"[(branches.index(day)-branches.index(base))%12]


for m,lines in a["day_columns"].items():
    row=c[int(m)-10]
    for i,line in enumerate(lines,1):
        month_branch=row[2][-1] if i>=row[6] else "戌"
        assert label(line[1],month_branch)==line[2]
assert label("戌","亥")=="閉" and a["day_columns"]["10"][0][-1]=="建"
print("B1110 OK: event order reverses within three months, daily labels and possible offsets distinguished")
