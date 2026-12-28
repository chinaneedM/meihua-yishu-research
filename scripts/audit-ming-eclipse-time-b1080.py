"""B1080 conditional arithmetic/provenance controls; no independent ephemeris or prediction test."""
from pathlib import Path
from fractions import Fraction as F
import json
root=Path(__file__).resolve().parents[1]
a=json.loads((root/"docs/MING-LUNAR-ECLIPSE-OBSERVATION-TIME-AUDIT-B1080.json").read_text())
r=json.loads((root/"docs/SOURCE-REGISTRY-R1.json").read_text())
def close(x,y,tol=1e-5): return abs(float(x)-float(y))<tol
n=0
def ck(ok):
    global n
    assert ok, f"check {n+1}"
    n+=1
c=a["record_roles"]["convention"]
ck(F(str(c["forecast_completed"])) == F(c["inside_ordinal"]-1)+F(str(c["inside_fraction"])))
ck(F(str(c["bureau_reference_completed"]))-F(str(c["forecast_completed"])) == F(str(c["gap_big_ke"])))
ck(15*100+3*F(100,6)+F("53.65")==F("1603.65"))
m=a["modern"]; es=m["events"]
ck(m["longitude_status"].startswith("approximate"))
ck([e["event"] for e in es]==["U1","greatest","U4"])
ck(es[2]["observed_completed_ke"] is None)
for e in es:
    ck(close((e["ut1_s"]+m["longitude_deg_east"]*240)%86400,e["lmt_s"]))
    ck(close(e["lmt_s"]+e["eot_s"],e["last_s"]))
    ck(close(2316727.5+e["ut1_s"]/86400,e["jd_ut1"],1e-8))
ck(close(es[1]["ut1_s"]-es[0]["ut1_s"],m["ut1_elapsed_s"]))
ck(close(m["ut1_elapsed_s"],5440.3))
ck(close(es[1]["last_s"]-es[0]["last_s"],m["apparent_elapsed_s"]))
ck(close(es[2]["ut1_s"]-es[0]["ut1_s"],m["full_partial_duration_s"]))
for mod in a["conditional_models"]["models"]:
    u=86400/mod["ke_per_day"]
    obs=[e["base_s"]+e["observed_completed_ke"]*u for e in es[:2]]
    ck(all(close(x,y) for x,y in zip(obs,mod["observation_s"])))
    ck(close(obs[1]-obs[0],mod["historical_elapsed_s"]))
    ck(close(obs[1]-obs[0]-m["ut1_elapsed_s"],mod["residual_vs_ut1_s"]))
    ck(close(mod["bureau_predicted_gap_s"],0.1075*u))
ck(a["case_gate"]["status"]=="NOT_IDENTIFIABLE_FOR_MEIHUA")
ck(a["ledger"]["new_predictive_validation"]==a["ledger"]["new_page_coverage"]==0)
# 29 aggregate checks; registry presence is deliberately a separate condition.
assert all(any(s["id"]==x["id"] and not s["image_verified"] for s in r["sources"]) for x in a["sources"])
assert a["ledger"]["production_software_changed"] is False
assert n==29,n
print(f"B1080 PASS: {n} arithmetic/provenance checks; no historical clock selection or predictive validation")
