"""Counterfactual Meihua inputs. No event is a divination or a test of efficacy."""
import itertools as it
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
old=runpy.run_path(str(ROOT/'scripts/audit-lichun-recap-b1158.py'))
p=old['p']
RULES=list(it.product('SK', (0,1), (0,1), (0,1)))
PAIRS=list(it.combinations(range(len(RULES)),2))
ALL=(1<<len(PAIRS))-1


def vector(row,r,rule):
    place,zi,solar_year,solar_month=rule
    token=r[place]
    d,_,minute,_=p['base']['parse'](token.replace('?', '-'))
    h=(minute+60)//120%12+1
    assert ('夜子' in token)==(minute>=1380)
    # Apply the post-term model. All changes of day in these rows stay in month.
    y={1772:5,1773:6,1774:7}[row['year']]
    m=row['month_position']
    size=p['k']['YEARS'][row['year']][m-1]
    if zi and minute>=1380:
        assert d<size
        d+=1
    if row['year']==1773 and m>=4:
        m-=1
    if solar_year and row['date']=='1774-02-04':
        y+=1
    if solar_month:
        m=p['k']['TERMS'].index(row['term'])//2+1
    return [y,m,d,h]


def matrix():
    out=[]
    for i,(row,r) in enumerate(zip(p['local_rows'](),old['source']['rows']),1):
        assert r['year']==row['year'] and r['term']==row['term']
        inputs=[vector(row,r,rule) for rule in RULES]
        outputs=[old['number'](*v) for v in inputs]
        out.append(dict(id=i,date=row['date'],term=row['term'],quality=r['quality'],
                        inputs=inputs,outputs=outputs))
    return out


def bitset(row,n):
    # n=3 is upper, lower, moving line. n=2 discards the moving line.
    return sum(1<<x for x,(a,b) in enumerate(PAIRS)
               if row['outputs'][a][:n]!=row['outputs'][b][:n])


def design(rows,n=3):
    masks={r['id']:bitset(r,n) for r in rows}
    def union(ids):
        v=0
        for i in ids:
            v|=masks[i]
        return v
    observed=union(masks)
    unique={v:[] for v in masks.values()}
    for i,v in masks.items():
        unique[v].append(i)
    for k in range(1,len(unique)+1):
        winners=[]
        for subset in it.combinations(unique,k):
            ids=sorted(unique[m][0] for m in subset)
            if union(ids)==observed:
                winners.extend(sorted(t) for t in it.product(*(unique[v] for v in subset)))
        if winners:
            winners.sort()
            return dict(minimum=k,sets=winners,required=sorted(set.intersection(*map(set,winners))),
                        different=observed.bit_count(),
                        equal_pairs=[list(pair) for j,pair in enumerate(PAIRS) if not (observed>>j)&1])
    raise AssertionError


def summarize(rows):
    clean=[r for r in rows if r['quality']=='explicit']
    count=lambda f:sum(bool(f(r)) for r in rows)
    def diff(r,i,j):
        return r['outputs'][i]!=r['outputs'][j]
    changes=[count(lambda r:diff(r,i,j)) for i,j in [(0,8),(0,4),(8,12),(0,2),(0,1)]]
    out=dict(all_rows=design(rows),explicit=design(clean),
             without_line=design(clean,2),changes=changes,
             one_row_max=max(len(set(map(tuple,r['outputs']))) for r in rows),
             drop_tail=design([r for r in clean if r['id']!=49])['equal_pairs'])
    return out


def brute(rows):
    # Independent exhaustive enumeration, no compression by identical partitions.
    # Include all 72 rows, not only the clearer subset.
    sig=[list(map(tuple,r['outputs'])) for r in rows]
    wins=[]
    tried=[]
    for n in range(1,4):
        count=0
        for ids in it.combinations(range(len(rows)),n):
            count+=1
            seen=set()
            for k in range(16):
                key=tuple(sig[j][k] for j in ids)
                if key in seen:
                    break
                seen.add(key)
            if len(seen)==16:
                wins.append([i+1 for i in ids])
        tried.append(count)
    return dict(tried=tried,winners=wins)


def check(data):
    rows=matrix()
    result=summarize(rows)
    def same(a,b):
        t=sum(a)-sum(b)
        return (a[3]-b[3])%8==0 and t%24==0
    tests=dict(
        matrix=rows==data['matrix'] and len(rows)==72 and len(RULES)==16,
        regenerate=result==data['report'] and data['rule_order']==list(map(list,RULES)),
        identity=all(same(r['inputs'][a],r['inputs'][b])==(r['outputs'][a]==r['outputs'][b])
                     for r in rows for a,b in PAIRS),
        all_pairs=result['all_rows']['different']==result['explicit']['different']==120,
        site_and_date=result['changes']==[33,2,1,1,15],
        last_spring=rows[48]['term']=='立春' and rows[48]['inputs'][0]==[6,12,23,1]
                    and rows[48]['inputs'][8]==[6,12,24,1],
        alias=rows[48]['outputs'][2]==rows[48]['outputs'][8]==rows[48]['outputs'][4]==[2,3,1],
        brute=brute(rows)==data['crosscheck']==dict(tried=[72,2556,59640],winners=[[8,24,49]]),
        disjoint=all(result[k]['sets']==[[8,24,49]] for k in
                     ('all_rows','explicit','without_line')),
        necessary=[len(design([r for r in rows if r['id']!=i])['equal_pairs'])
                   for i in (8,24,49)]==[4,2,8],
        required=49 in result['explicit']['required'] and len(result['drop_tail'])>=8,
        witness=all(r['quality']=='explicit' for r in rows if r['id'] in (8,24,49)),
        test_all=all(len({tuple(tuple(rows[i-1]['outputs'][a]) for i in ids)
                          for a in range(16)})==16 for ids in result['all_rows']['sets']))
    assert all(tests.values()),tests
    return tests


if __name__=='__main__':
    record=json.loads((ROOT/'docs/CALENDAR-FINGERPRINTS-B1159.json').read_text())
    assert check(record['data'])==record['review']['checks']
    print('B1159 PASS',len(record['review']['checks']))
