"""Research-only B1195: real civil offset transition, hypothetical calendar mappings.
Requires Python zoneinfo with Pacific/Apia and pyswisseph; no production integration.
Solar dates are explicitly unwrapped arithmetic conventions, not physical lunar dates.
"""
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import json
import swisseph as swe

LON = -171.7812
APIA = ZoneInfo('Pacific/Apia')
HKO = ZoneInfo('Asia/Hong_Kong')
CAL = {29: (12, 5), 30: (12, 6), 31: (12, 7)}
Y = 4  # Xin-mao year, Mao is 4 in the usual year-branch count

def R(x, n):
    return (x-1) % n + 1

def h(t):
    return ((t.hour*3600+t.minute*60+t.second+3600)//7200)%12+1

def cast(date, clock):
    assert date.year == 2011 and date.month == 12 and date.day in CAL
    m,d = CAL[date.day]
    A=Y+m+d; T=A+h(clock)
    return [R(A,8),R(T,8),R(T,6)]

def run():
    out=[]
    for text in ['2011-12-30T09:59:59','2011-12-30T10:00:00','2011-12-30T10:28:00']:
        u=datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        c=u.astimezone(APIA); hk=u.astimezone(HKO)
        # UTC is used as UT1 approximation; not precision historical UT1 reconstruction.
        jd=swe.julday(u.year,u.month,u.day,u.hour+u.minute/60+u.second/3600)
        eq=swe.time_equ(jd)*86400
        mean=u.replace(tzinfo=None)+timedelta(seconds=LON*240)
        app=mean+timedelta(seconds=eq)
        clocks={'civil':c,'mean_west':mean,'apparent_west':app,'mean_east':mean+timedelta(days=1),'apparent_east':app+timedelta(days=1)}
        out.append({'utc':u.isoformat(),'eot_seconds':round(eq,3),'civil_offset_hours':c.utcoffset().total_seconds()/3600,'hk_date':hk.date().isoformat(),'clocks':{k:{'clock':v.isoformat(timespec='milliseconds'),'hour_number':h(v),'hypothetical_date_lookup':cast(v.date(),v),'fixed_hk_date_lookup':cast(hk.date(),v)} for k,v in clocks.items()}})
    a,b,c=out
    assert [a['civil_offset_hours'],b['civil_offset_hours']]==[-10,14]
    assert a['clocks']['civil']['hour_number']==b['clocks']['civil']['hour_number']==1
    assert a['clocks']['civil']['hypothetical_date_lookup']==[5,6,4]
    assert b['clocks']['civil']['hypothetical_date_lookup']==[7,8,6]
    for k in ['mean_west','apparent_west','mean_east','apparent_east']:
        assert a['clocks'][k]['hypothetical_date_lookup']==b['clocks'][k]['hypothetical_date_lookup']
    for r in out:
        assert r['clocks']['mean_west']['hour_number']==r['clocks']['mean_east']['hour_number']
        assert r['clocks']['apparent_west']['hour_number']==r['clocks']['apparent_east']['hour_number']
        assert r['clocks']['mean_west']['hypothetical_date_lookup']!=r['clocks']['mean_east']['hypothetical_date_lookup']
        for k in ['mean','apparent']:
            assert r['clocks'][k+'_west']['fixed_hk_date_lookup']==r['clocks'][k+'_east']['fixed_hk_date_lookup']
    assert [c['clocks'][k]['hour_number'] for k in ['civil','mean_west','apparent_west']]==[1,1,12]
    assert len({tuple(c['clocks'][k]['hypothetical_date_lookup']) for k in ['civil','mean_west','apparent_west']})==3
    return {'swe_version':swe.version,'longitude':LON,'calendar_dates':CAL,'rows':out,'assertions':'PASS'}

if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2))
