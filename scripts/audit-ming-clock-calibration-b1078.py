"""B1078: compare conditional instrument geometry, without selecting a historical clock."""
from math import sin, cos, tan, atan, asin, atan2, hypot, radians, degrees, isclose
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "docs/MING-CLOCK-CALIBRATION-AND-CASE-IDENTIFIABILITY-B1078.json").read_text(encoding="utf-8"))
def crossing(lat, dec, angle):
    p,d,a = map(radians,(lat,dec,angle))
    k=tan(a)*sin(p)
    v=-tan(a)*cos(p)*tan(d)
    h=atan(k)+asin(v/hypot(1,k))
    assert isclose(sin(h), tan(a)*(sin(p)*cos(h)-cos(p)*tan(d)),abs_tol=1e-12)
    return 4*degrees(h)
def dial(lat,dec,angle):
    p,d,a = map(radians,(lat,dec,angle))
    y,z=sin(d-p),cos(d-p)
    return abs(4*degrees(atan2(sin(a)*y,cos(p)*z-sin(p)*cos(a)*y)))
def main():
    geo=A["geometry"]
    grouped={}
    assert len(geo["rows"])==12
    for r in geo["rows"]:
        lat, d, a=geo["latitude_deg"],r["declination_deg"],r["angle_deg"]
        assert abs(crossing(lat,d,a)-r["vertical_plane_crossing_minutes"])<1e-6
        assert abs(dial(lat,d,a)-r["tilted_equatorial_dial_at_true_noon_minutes"])<1e-6
        assert abs(a*4-r["longitude_shift_control_minutes"])<1e-6
        grouped.setdefault(r["angle_label"],[]).append(r)
    for label, rows in grouped.items():
        assert [r["declination_deg"] for r in rows]==[-23.5,0,23.5]
        times=[r["vertical_plane_crossing_minutes"] for r in rows]
        fixed=[r["longitude_shift_control_minutes"] for r in rows]
        assert len(set(fixed))==1
        if label=="true_meridian":
            assert times==[0,0,0]
        else:
            assert times[0]>times[1]>times[2]>0
    for r in geo["unit_candidates"]:
        k=r["ke_per_day"]
        assert k in (100,96) and r["fen_per_ke"]==100
        assert isclose(1.44*1440/k,r["winter_minutes"])
        assert isclose(.51*1440/k,r["summer_minutes"])
        assert isclose(.5*1440/k,r["half_ke_minutes"])
    assert len(A["case_admission"])==8
    assert all(r["missing"] and r["status"]!="discriminating" for r in A["case_admission"])
    assert A["catalogue"]["status"]=="catalogue_only_no_original_page"
    src={r["id"]:r for r in json.loads((ROOT/"docs/SOURCE-REGISTRY-R1.json").read_text(encoding="utf-8"))["sources"]}
    for r in A["source_records"]:
        assert src[r["id"]]["url"]==r["url"] and not src[r["id"]]["image_verified"]
    assert A["ledger"]["new_page_coverage"]==A["ledger"]["new_predictive_validation"]==0
    assert not A["ledger"]["production_software_changed"]
    print("B1078 PASS: 12 geometry rows, 2 conditional unit systems, 8 evidence admission records")
if __name__=="__main__":
    main()
