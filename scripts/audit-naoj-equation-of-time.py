"""Optional audit, not runtime. Requires locally installed pyswisseph; compare NAOJ 0h UT1 data."""
import json,math,statistics,pathlib,swisseph as swe
p=pathlib.Path(__file__).resolve().parents[1]/'docs/NAOJ-EOT-FIXTURES-B072.json'
a=json.loads(p.read_text(encoding='utf-8'))['months']
wrap=lambda x:(x+180)%360-180
rad=math.pi/180
def usno(j):
    d=j-2451545.;g=(357.529+.98560028*d)%360;q=(280.459+.98564736*d)%360;L=(q+1.915*math.sin(g*rad)+.020*math.sin(2*g*rad))%360;e=23.439-.00000036*d
    ra=math.degrees(math.atan2(math.cos(e*rad)*math.sin(L*rad),math.cos(L*rad)))%360
    return wrap(q-ra)*240
rows=[]
for month,vals in a.items():
    y,m=map(int,month.split('-'))
    for i,v in enumerate(vals,1):
        j=swe.julday(y,m,i,0)
        rows.append((f'{month}-{i:02}',v,swe.time_equ(j)*86400,usno(j)))
assert len(rows)==122
for i,n in [(2,'moshier'),(3,'usno')]:
    errs=[abs(r[i]-r[1]) for r in rows];w=rows[errs.index(max(errs))]
    print(json.dumps(dict(model=n,samples=len(rows),mean=statistics.mean(errs),maximum=max(errs),worst=w),ensure_ascii=False))
