from itertools import combinations
import json
from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
base=runpy.run_path(str(root/'scripts/check-zhongfu-steps-b1352.py'))
bits, windows, swap=map(base.get, ('bits','windows','swap'))
def test():
    target=bits['中孚']
    swaps={}
    for i,j in combinations(range(1,7),2):
        h=swap('中孚',i,j)
        if h=='中孚':
            continue
        assert h not in swaps and swap(h,i,j)=='中孚'
        swaps[h]=[i,j]
    all4={h for h,v in bits.items()if v.count('1')==4}
    assert len(all4)==15 and len(swaps)==8
    assert set(swaps)=={h for h in all4 if sum(a!=b for a,b in zip(target,bits[h]))==2}
    valid={}
    for s in ['离','离坎','离坎乾']:
        valid[s]=sorted(h for h in swaps if set(s)<=set(windows(h)))
    valid['second']=sorted(h for h in swaps if set(windows(h)[:2])==set('坎离'))
    valid['second_yang']=sorted(h for h in valid['second'] if bits[h][1]=='1')
    valid['fifth_yang']=sorted(h for h in swaps if set(windows(h)[2:])==set('坎离') and bits[h][4]=='1')
    assert list(map(len,valid.values()))==[6,4,2,2,1,1]
    assert valid['second_yang']==['讼'] and valid['fifth_yang']==['需']
    assert set(valid['second'])=={'家人','讼'}
    assert bits['需']==bits['讼'][::-1]
    assert {h for h in all4 if bits[h][:4]=='0101'}=={'讼'}
    return dict(candidates=[[i,j,h,bits[h],windows(h)]for h,(i,j)in swaps.items()],groups=valid)
if __name__=='__main__':
    p=root/'docs/REVERSE-SEARCH-FOR-ZHONGFU-AND-THE-SECOND-LINE-B1353.json'
    assert test()==json.loads(p.read_text())['data']['test']
    print('PASS 15 four-yang patterns, 8 one-swap parents')
