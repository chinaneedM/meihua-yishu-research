"""Research-only arithmetic on transcribed Mei Wending table and 1871 almanac.
Does not validate historical measurements, calendar adoption or casting conventions.
"""
import json
from fractions import Fraction

# Wikisource transcription, 歲周地度合考 / 里差考, lines 595–612.
ROWS = [
    ('朝鮮',1,2,10), ('盛京',1,2,0), ('浙江、福建',1,0,12),
    ('江南',1,0,8), ('山東',1,0,5), ('江西',-1,0,10),
    ('河南、湖廣',-1,1,0), ('廣東、山西',-1,1,5),
    ('廣西、陝西',-1,2,4), ('貴州',-1,2,8), ('四川',-1,3,7),
    ('雲南',-1,4,8),
]
# Complete day/night numeric pairs in the same transcription, lines 574–587.
# Zhejiang lacks an explicit pair in this text layer; do not fill it.
DAY_NIGHT = [
    ('京師',59,7,36,8), ('盛京',60,4,35,11), ('山西',58,8,37,7),
    ('山東、朝鮮',57,13,38,2), ('河南、陝西',57,1,38,14),
    ('江南',56,6,39,9), ('湖廣',56,2,39,13), ('四川',55,11,40,4),
    ('江西',55,7,40,8), ('福建、廣西',54,12,41,3),
    ('貴州',54,4,41,11), ('雲南',54,0,42,0), ('廣東',53,11,42,4),
]
MONTHS = [30,30,29,30,30,29,30,29,30,29,29,30]

def run():
    rows=[]
    for name,sign,ke,fen in ROWS:
        minutes=sign*(15*ke+fen)
        rows.append({'name':name,'offset_minutes':minutes,'implied_relative_degrees':str(Fraction(minutes,4))})
    assert len(rows)==12 and sum(len(r['name'].split('、')) for r in rows)==16
    assert [r['offset_minutes'] for r in rows]==[40,30,12,8,5,-10,-15,-20,-34,-38,-52,-68]
    totals=[(n,15*(dk+nk)+df+nf) for n,dk,df,nk,nf in DAY_NIGHT]
    assert len(totals)==13 and all(total==1440 for _,total in totals)
    assert len(MONTHS)==12 and MONTHS.count(30)==7 and sum(MONTHS)==355
    # Illustrative only, no historical event assigned to these clock labels.
    cases=[]
    for name,minute,delta in [('雲南',30,-68),('朝鮮',1420,40)]:
        day,local=divmod(minute+delta,1440)
        cases.append({'name':name,'capital_minute':minute,'offset':delta,'day_index':day,'local_minute':local})
    assert [(x['day_index'],x['local_minute']) for x in cases]==[(-1,1402),(1,20)]
    # Relative ordering is invariant if the same coordinate translation is applied to both times.
    for d in [r['offset_minutes'] for r in rows]:
        for e,t in [(30,50),(1420,1430),(1450,1430)]:
            assert (e+d)-(t+d)==e-t
    return {'result':'PASS','offset_rows':rows,'locations_count':16,'day_night_pairs':totals,
            'month_lengths_1871':MONTHS,'year_days':sum(MONTHS),'conditional_date_examples':cases,
            'equal_ke_seconds':{'100_per_day':864,'96_per_day':900},
            'scope':'transcription arithmetic; illustrative fixed translations; no empirical or casting claim'}
if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,separators=(',',':')))
