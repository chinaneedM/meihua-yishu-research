"""Verify occurrences in the pinned 386-item edition. Optional input format as B1314."""
import json
import runpy
import sys
from collections import Counter
from pathlib import Path
root = Path(__file__).resolve().parents[1]
def check(pages=None):
    edition=runpy.run_path(str(root/'scripts/check-blood-lines-b1314.py'))
    edition['verify'](pages)
    audit=json.loads((root/'docs/PHEASANTS-IN-THE-LINES-AND-TRIGRAM-POSITIONS-B1350.json').read_text())['data']
    occ=audit['occurrences']
    assert len(occ)==6 and len({(h,n) for h,n,*_ in occ})==6
    assert Counter(t for h,n,t,*_ in occ)=={'雉':2,'禽':4}
    for h,n,t,sid,ln,label,slot in occ:
        item=edition['audit']['index'][h]
        assert (sid,ln,label)==(item['source'],item['lines'][n-1],item['positions'][n-1])
        bits=edition['words'][h]
        name=dict(zip(('111','110','101','100','011','010','001','000'),'乾兑离震巽坎艮坤'))
        assert slot==''.join(name[bits[a:a+3]]for a in [3,0,2,1])
        if t=='雉':
            assert slot[0]=='离' and '巽'in slot
    assert sum(1 for x in edition['words'].values() if x[3:]=='101')==8
    if pages is not None:
        matches={(h,n,c) for h,rows in pages.items() for n,row in enumerate(rows,1) for c in '雉禽雞鷄鸡' if c in row}
        assert matches=={tuple(r[:3])for r in occ}
if __name__=='__main__':
    check(json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else None)
    print("PASS", "386 texts" if len(sys.argv)>1 else "index and trigram positions")
