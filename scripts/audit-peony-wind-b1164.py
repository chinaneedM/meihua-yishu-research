"""Local consistency checks for a manuscript. No source image included."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
TRI={'乾':(1,1,1),'兑':(1,1,0),'离':(1,0,1),'震':(1,0,0),
     '巽':(0,1,1),'坎':(0,1,0),'艮':(0,0,1),'坤':(0,0,0)}
INDEX=list(TRI)


def prior():
    pages=list(range(1,12))
    for n in [1140,1141,1143,1144]:
        prev=json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())
        evidence=prev.get('evidence') or prev.get('new_manuscript_pages') or [prev['additional_page']]
        pages.extend(r['physical_page'] for r in evidence)
    assert len(pages)==len(set(pages))==44
    return sorted(pages)


def peony():
    a=6+3+16
    b=a+4
    upper,lower=INDEX[(a-1)%8],INDEX[(b-1)%8]
    line=(b-1)%6+1
    vals=list(TRI[lower]+TRI[upper])
    reverse={bits:name for name,bits in TRI.items()}
    mutual=[reverse[tuple(vals[k:k+3])] for k in (2,1)]
    vals[line-1]^=1
    return dict(sum_before=a,sum_after=b,upper=upper,lower=lower,line=line,
                changed=[reverse[tuple(vals[3:])],reverse[tuple(vals[:3])]],mutual=mutual)


def check(d):
    old=prior()
    add=[x['physical_page'] for x in d['reads']]
    z=peony()
    # This only tests the two specific readings, not a general recipe for wind.
    direction={'南':'离','东':'震','北':'坎','西':'兑'}
    names={'巽离':'家人','巽震':'益','巽坎':'涣','巽兑':'中孚'}
    seen=lambda seq:[names['巽'+direction[v]] for v in seq]
    checks=dict(
        old=old==d['prior'] and 25 in old,
        new=add==[26,40,94] and not set(old)&set(add),
        coverage=sorted(old+add)==list(range(1,44))+list(range(93,97)),
        remaining=sorted(set(range(1,97))-set(old+add))==list(range(44,93)),
        footer=all(r['physical_page']-1==r['image_footer']==r['pdf_zero_based'] for r in d['reads']),
        identity=d['pdf']['bytes']==4941262 and d['pdf']['pages']==96,
        sum=z==d['peony'] and (z['sum_before'],z['sum_after'])==(25,29),
        residue=(z['upper'],z['lower'],z['line'])==('乾','巽',5),
        change=z['changed']==['离','巽'] and z['mutual']==['乾','乾'],
        branch=[n for n in range(1,13) if n+3+16==25]==[6],
        stages=divmod(29,6)==(4,5) and divmod(29,8)==(3,5),
        origin=seen('南东')==d['wind']['labels']==['家人','益'],
        reverse=seen('北西')==d['wind']['counterfactual']==['涣','中孚'],
        date=d['copy_date_by_colophon'] is None)
    assert all(checks.values()),checks
    return checks


if __name__=='__main__':
    rec=json.loads((ROOT/'docs/PEONY-WIND-B1164.json').read_text())
    assert check(rec['data'])==rec['review']['checks']
    print('B1164 PASS',len(rec['review']['checks']))
