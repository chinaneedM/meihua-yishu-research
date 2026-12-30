"""Furuichi I.31–34. Keep the hour name, its branch index and the actual operand distinct."""
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT=Path(__file__).resolve().parents[1]


def earlier(n):
    return json.loads(next((ROOT/'docs').glob(f'*-B{n}.json')).read_text())


def r(x,n):
    return (x-1)%n+1


def compare(d):
    rows=d['table']
    idx={a[0]:a[3] for a in rows}
    label={a[0]:a[2] for a in rows}
    pairs={str(i):[a[0] for a in rows if a[2]==i] for i in range(4,10)}
    trials=[]
    for name,branch,top,low,total,line in d['examples']:
        operands=[idx[branch],label[branch]]
        sums=[top+low+v for v in operands]
        trials.append([name,sums,[r(s,6) for s in sums]])
    return dict(pairs=pairs,trials=trials,
                same_sum=[b for b in idx if idx[b]==label[b]],
                same_line=[b for b in idx if (idx[b]-label[b])%6==0],
                same_lower_if_hour_added=[b for b in idx if (idx[b]-label[b])%8==0])


def check(d):
    old=earlier(1025)
    c=old['calculation']
    records=c['independent_examples']+[c['printed']]
    rows=d['table']
    z=compare(d)
    values={row[0]:row[3] for row in rows}
    pairs=[tuple(values[k] for k in pair) for pair in z['pairs'].values()]
    tests={
        'source':d['original']==old['witnesses']['Furu'],
        'branch_sequence':sorted((v,b) for b,_,_,v in rows)==list(enumerate('子丑寅卯辰巳午未申酉戌亥',1)),
        'day_night':all([r[0] for r in rows if r[1]==s]==list(seq)
                        for s,seq in [('昼','卯辰巳午未申'),('夜','酉戌亥子丑寅')]),
        'numerical_names':all(n==10-r(i,6) for _,_,n,i in rows),
        'separate_pairs':all(len(pair)==2 and abs(pair[0]-pair[1])==6 for pair in pairs),
        'printed_examples':len(records)==len(d['examples'])==3 and
            all((a[0],*a[2:])==tuple(b[k] for k in ('original','upper','lower','total','move'))
                for a,b in zip(d['examples'],records)),
        'replay':z==d['computed'],
        'branch_totals':all(a[1][0]==b[4] and a[2][0]==b[5] for a,b in zip(z['trials'],d['examples'])),
        'hour_name_control':z['trials']==[['渐',[19,21],[1,3]],['丰',[12,12],[6,6]],['升',[22,20],[4,2]]],
        'zero_means_top':r(12,6)==6,
        'same_sum':z['same_sum']==['辰','未'],
        'same_line':set(z['same_line'])==set('丑辰未戌'),
        'same_lower':set(z['same_lower_if_hour_added'])==set('子辰未亥'),
        'paired_mod_six':all(r(s+i,6)==r(s+j,6) for i,j in pairs for s in range(1,25)),
        'paired_mod_eight':all(r(s+i,8)!=r(s+j,8) for i,j in pairs for s in range(1,25)),
        'no_clock_boundary':d['modern_time_boundary'] is None,
    }
    if not all(tests.values()):
        raise ValueError([k for k,v in tests.items() if not v])
    return tests


if __name__=='__main__':
    receipt=earlier(1180)
    data=receipt['data']
    tests=check(data)
    if tests!=receipt['review']['checks']:
        raise ValueError('test receipt')
    n=0
    if len(sys.argv)==3 and sys.argv[1]=='--directory':
        path=Path(sys.argv[2])/'furu.pdf'
        if sha256(path.read_bytes()).hexdigest()!=data['original']['sha256']:
            raise ValueError('furu.pdf')
        n=1
    elif len(sys.argv)!=1:
        raise SystemExit('usage: audit-hour-names-and-operands-b1180.py [--directory DIR]')
    print(f'B1180 PASS {len(tests)} checks, {n} source hashes, 12 branches, 6 ambiguous labels, 3 printed examples')
