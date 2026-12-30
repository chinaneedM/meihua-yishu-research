"""No new observations. Leave one almanac year out and freeze corrections.
Simplified Fourier controls use the published nominal term angles, not day of year.
"""
import json
import math
import runpy
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'docs/JOSEON-ALMANACS-B1151.json'
TARGET = ROOT/'docs/TERM-CLOCK-IDENTIFIABILITY-B1153.json'
base = runpy.run_path(str(ROOT/'scripts/audit-joseon-almanacs-b1151.py'))
YEARS = (1772,1773,1774)
MODELS = ('raw','constant','annual','annual_and_semiannual','same_term')


def basis(deg, n):
    a = math.radians(deg)
    return [1.] + [f(j*a) for j in range(1,n+1) for f in (math.sin,math.cos)]


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def least_squares(train, key, n):
    xs=[basis(t['longitude'],n) for t in train]
    ys=[t['residual'][key] for t in train]
    cols=list(zip(*xs))
    mat=[[dot(c,x) for x in cols]+[dot(c,ys)] for c in cols]
    for i in range(len(cols)):
        k=max(range(i,len(cols)),key=lambda j:abs(mat[j][i]))
        mat[i],mat[k]=mat[k],mat[i]
        assert abs(mat[i][i])>1e-8
        mat[i]=[v/mat[i][i] for v in mat[i]]
        for j in range(len(cols)):
            if j!=i:
                mat[j]=[v-mat[j][i]*w for v,w in zip(mat[j],mat[i])]
    return [row[-1] for row in mat]


def evaluate(rows, site='Hanyang'):
    result=[]
    for year in YEARS:
        train=[r for r in rows if r['year']!=year]
        test=[r for r in rows if r['year']==year]
        assert {r['year'] for r in train} == set(YEARS)-{year}
        assert {r['date'] for r in train}.isdisjoint(r['date'] for r in test)
        for scale in ['mean','apparent']:
            key=site+'.'+scale
            offsets={a:st.mean(r['residual'][key] for r in train if r['longitude']==a)
                     for a in {r['longitude'] for r in train}}
            a1=least_squares(train,key,1)
            a2=least_squares(train,key,2)
            const=st.mean(r['residual'][key] for r in train)
            for row in test:
                angle=row['longitude']
                assert angle in offsets
                corrections=[0,const,dot(a1,basis(angle,1)),dot(a2,basis(angle,2)),offsets[angle]]
                result.append(dict(year=year,date=row['date'],term=row['term'],scale=scale,
                    errors={m:round(row['residual'][key]-c,6) for m,c in zip(MODELS,corrections)}))
    return result


def summarize(results,year=None):
    out={}
    pairs={}
    for s in ['mean','apparent']:
        entries=[r for r in results if (year is None or r['year']==year) and r['scale']==s]
        pairs[s]={r['date']:r['errors']['same_term'] for r in entries}
        out[s]={k:round(st.mean(abs(r['errors'][k]) for r in entries),5) for k in MODELS}
    a,b=pairs.values()
    assert a.keys()==b.keys()
    out['n']=len(a)
    out['same_term_bound']=round(st.mean(abs(a[k]-b[k]) for k in a),5)
    out['same_term_max']=round(max(abs(a[k]-b[k]) for k in a),5)
    return out


def run():
    data=json.loads(SOURCE.read_text())['data']
    base['check'](data)
    rows=base['derive'](data)
    full=[r for r in rows if r['fen'] is not None]
    clear=[r for r in full if (r['year'],r['term'])!=(1773,'冬至')]
    results=evaluate(full)
    report={'primary':summarize(results),'without_faint':summarize(evaluate(clear)),
            'if_no_fen_is_zero':summarize(evaluate(rows)),'alternate_site':summarize(evaluate(full,'Beijing')),
            'folds':[summarize(results,y) for y in YEARS]}
    # One-year calibration using the single genuinely overlapping subset.
    means={a:st.mean(r['residual']['Hanyang.apparent'] for r in full
                     if r['year']==1772 and r['longitude']==a)
           for a in {r['longitude'] for r in full if r['year']==1772}}
    matched=[r for r in full if r['year']!=1772 and r['longitude'] in means]
    def forward(scale):
        key='Hanyang.'+scale
        earlier={r['longitude']:r['residual'][key] for r in full if r['year']==1772}
        return round(st.mean(abs(r['residual'][key]-earlier[r['longitude']]) for r in matched),5)
    report['forward']={'n':len(matched),'mean':forward('mean'),'apparent':forward('apparent')}
    a=report['primary']
    checks=dict(labels=len(full)==a['n']==66, folds=[x['n'] for x in report['folds']]==[22]*3,
        one_per_clock=len(results)==132 and len({(r['date'],r['scale']) for r in results})==132,
        raw=a['apparent']['raw']<a['mean']['raw'],reproduce=all(
            round(a[s]['raw'],3)==data['comparison']['mae']['Hanyang.'+s] for s in ('mean','apparent')),
        bound=abs(a['mean']['same_term']-a['apparent']['same_term'])<=a['same_term_bound']+1e-5,
        invariant=all(abs(a[s]['same_term']-report['alternate_site'][s]['same_term'])<.002
                      for s in ('mean','apparent')),
        forward=report['forward']['n']>0)
    assert all(checks.values()),checks
    return report,results,checks


if __name__=='__main__':
    report,results,checks=run()
    saved=json.loads(TARGET.read_text())['data']
    assert saved['report']==report and saved['test_errors']==results
    print(checks)
