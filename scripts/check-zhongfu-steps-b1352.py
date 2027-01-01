"""Four consecutive three-line windows per hexagram, indices from the bottom."""
from itertools import combinations
from pathlib import Path
import runpy
import json
root=Path(__file__).resolve().parents[1]
bits=runpy.run_path(str(root/'scripts/check-qian-static-b1282.py'))['L']
by_bits={v:h for h,v in bits.items()}
tr=dict(zip(('111','110','101','100','011','010','001','000'),'乾兑离震巽坎艮坤'))

def windows(h):
    b=bits[h]
    return ''.join(tr[b[i:i+3]] for i in range(4))
def swap(h,i,j):
    v=list(bits[h])
    v[i-1],v[j-1]=v[j-1],v[i-1]
    return by_bits[''.join(v)]
def flip(h,i):
    v=list(bits[h]);v[i-1]=str(1-int(v[i-1]))
    return by_bits[''.join(v)]
def run():
    assert swap('讼',1,4)=='中孚'
    assert flip('中孚',2)=='益'
    assert flip('中孚',6)=='节'
    rows=[[h,bits[h],windows(h)]for h in ('讼','中孚','益','节')]
    assert rows[0][2]=='坎离巽乾'
    assert rows[1][2]=='兑震艮巽'
    assert rows[2][2]=='震坤艮巽'
    assert all(not set('震离乾')<=set(v) for h,b,v in rows)
    cover=[h for h in bits if set('震离乾')<=set(windows(h))]
    return dict(rows=rows,all_three=cover)
if __name__=='__main__':
    result=run()
    path=root/'docs/YU-FAN-ZHONGFU-WIND-CRANE-AND-VOICE-B1352.json'
    assert result==json.loads(path.read_text())['data']['test']
    print('PASS',result)
