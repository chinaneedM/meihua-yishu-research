"""Check a proposed input substitution, without assigning it to a witness."""
from itertools import product
from collections import Counter
from pathlib import Path
import json

def check():
    names = '乾兑离震巽坎艮坤'
    def stop(n, m):
        assert n > 0
        while n > m:
            n -= m
        return n
    def trace(n, hour):
        return names[stop(n,8)-1]+names[stop(n+hour,8)-1],stop(n+hour,6)
    freq=Counter()
    for n,k,h in product(range(1,73),range(1,73),range(1,13)):
        a,b=trace(n,h),trace(k,h)
        assert (a[0]==b[0])==((n-k)%8==0)
        assert (a==b)==((n-k)%24==0)
        freq['same' if a==b else 'line_only_diff' if a[0]==b[0] else 'trigrams_diff']+=1
    cases=[[n,*trace(n,9)] for n in range(1,73) if trace(n,9)[0]=='兑离']
    assert [x[0] for x in cases if x[-1]==1]==[10,34,58]
    assert [trace(n,9)[0][0] for n in (8,16,24)]==['坤']*3
    return dict(counts=dict(freq),cases=cases)
if __name__=='__main__':
    audit=Path(__file__).resolve().parents[1]/'docs/BIRD-COUNT-REMAINDERS-AND-LINE-TEST-B1340.json'
    assert check()==json.loads(audit.read_text())['data']['test']
    print('PASS 62208 ordered substitutions')
