"""B1186: independent calendar projection and controlled same-date comparison."""
import json
from datetime import datetime, timedelta, timezone, date
from pathlib import Path

def main():
    import swisseph as s
    from scipy.optimize import brentq
    a=json.loads(Path("docs/VIETNAM-1968-CALENDAR-REFERENCE-B1186.json").read_text(encoding="utf-8"))["data"]
    f=lambda t:(s.calc_ut(t,s.MOON,s.FLG_MOSEPH)[0][0]-s.calc_ut(t,s.SUN,s.FLG_MOSEPH)[0][0]+180)%360-180
    for row,(y,m,d,h) in zip(a["astronomy"]["conjunctions"],[(1967,12,31,3.5),(1968,1,29,16.5),(1968,2,28,7)]):
        j=s.julday(y,m,d,h,s.GREG_CAL)
        t=brentq(f,j-.5,j+.5,xtol=1e-10)
        assert abs(t-row["jd_ut"])*86400<60 and abs(f(t))<1e-5
        yy,mm,dd,hh=s.revjul(t,s.GREG_CAL)
        u=datetime(yy,mm,dd,tzinfo=timezone.utc)+timedelta(hours=hh)
        for z in (7,8):
            assert u.astimezone(timezone(timedelta(hours=z))).date().isoformat()==row[f"east{z}"][:10]
    r=lambda n,m:(n-1)%m+1
    c=lambda b,h:(r(b,8),r(b+h,8),r(b+h,6))
    n=(date(1968,2,28)-date(1968,1,29)).days
    assert n==30 and all(c(11+i,h)!=c(50 if i==0 else 10+i,h) for i in range(n) for h in range(1,13))
    assert c(11,11)==(3,6,4) and c(50,11)==(2,5,1)
    print(json.dumps({"result":"PASS","batch":"B1186","date_count":n,"comparisons":n*12},separators=(",",":")))
if __name__=="__main__":
    main()
