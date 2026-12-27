"""Optional research audit only; requires locally installed pyswisseph.
Compare USNO approximation and explicit Moshier/Swiss apparent sidereal-time calculation.
All timestamps are UT1 labels. No runtime dependency or historical clock policy.
"""
import swisseph as swe,math,datetime,statistics,json
start=swe.julday(2025,1,1,0); end=swe.julday(2027,1,1,0)
rad=math.pi/180
wrap=lambda x:(x+180)%360-180
def usno(j):
    d=j-2451545.;g=(357.529+.98560028*d)%360;q=(280.459+.98564736*d)%360;L=(q+1.915*math.sin(g*rad)+.020*math.sin(2*g*rad))%360;e=23.439-.00000036*d
    ra=math.degrees(math.atan2(math.cos(e*rad)*math.sin(L*rad),math.cos(L*rad)))%360
    return wrap(q-ra)*240
rows=[];max_equ=0;flags=set();max_step=0;last=None
for i in range(round((end-start)*24)):
    j=start+i/24; u=usno(j); pos,flag=swe.calc_ut(j,swe.SUN,swe.FLG_MOSEPH|swe.FLG_EQUATORIAL);flags.add(flag)
    m=wrap((swe.sidtime(j)-((j+.5)%1)*24)*15-pos[0]-180)*240
    diff=abs(u-m); eq=swe.time_equ(j)*86400;max_equ=max(max_equ,abs(eq-m))
    if last is not None:max_step=max(max_step,abs(m-last))
    last=m; rows.append((diff,i,u,m))
worst=max(rows);mi=min(rows,key=lambda r:r[3]);ma=max(rows,key=lambda r:r[3]);stamp=lambda i:(datetime.datetime(2025,1,1)+datetime.timedelta(hours=i)).isoformat()
print(json.dumps(dict(samples=len(rows),flags=sorted(flags),mean_abs=statistics.mean(r[0] for r in rows),max_abs=worst[0],max_date=stamp(worst[1]),max_models=[worst[2],worst[3]],min_eq=mi[3],min_date=stamp(mi[1]),max_eq=ma[3],max_eq_date=stamp(ma[1]),max_hour_step=max_step,max_swe_api_difference=max_equ),ensure_ascii=False))
