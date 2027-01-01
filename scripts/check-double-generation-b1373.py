"""Exhaust the inner four bits before comparing with the named 384-case catalog."""
import json
import runpy
from collections import Counter
from itertools import product
from pathlib import Path

tri = dict(zip("111 110 101 100 011 010 001 000".split(),"乾兑离震巽坎艮坤"))
phase = dict(zip("乾兑离震巽坎艮坤","金金火木木水土土"))
child = dict(zip("金水木火土","水木火土金"))
overcomes = dict(zip("金木土水火","木土水火金"))


def middle(b):
    return tri[b[1:4]],tri[b[2:5]]


def proof():
    shared = {}
    for i in range(16):
        q = format(i,'04b')
        m,n = tri[q[:3]],tri[q[1:]]
        if phase[m] != phase[n]:
            continue
        target = child[phase[m]]
        lower = [tri[a+q[:2]] for a in '01']
        upper = [tri[q[2:]+a] for a in '01']
        assert target not in [phase[t] for t in lower+upper]
        shared[q]=[m+n,target,lower,upper]
    assert set(shared)=={'0000','0001','1110','1111'}
    return shared


def check():
    proof_rows = proof()
    lib = runpy.run_path(str(Path(__file__).with_name('check-body-position-b1364.py')))
    bits = lib['src']['L']
    assert set(bits.values())=={format(i,'06b') for i in range(64)}
    totals = Counter()
    special = []
    for h,b in bits.items():
        for n in range(1,7):
            pair,body = lib['catalog'][h,n]
            assert pair==tri[b[3:]]+tri[b[:3]]
            assert body==pair[0 if n<4 else 1]
            lower,upper = middle(b)
            generated = [child[phase[t]]==phase[body] for t in (lower,upper)]
            assert not all(generated)
            assert generated==[lib['relation'](body,t)=='用生体' for t in (lower,upper)]
            totals['both_control']+=all(overcomes[phase[t]]==phase[body] for t in (lower,upper))
            totals['single_generate']+=any(generated)
            totals['neither_generate']+=not any(generated)
            if h in ('乾','坤'):
                x=list(b)
                x[n-1]='10'[int(x[n-1])]
                alt=middle(''.join(x))
                assert not all(child[phase[t]]==phase[body] for t in alt)
                special.append([h,n,''.join(alt)])
    assert len(special)==12
    assert totals['single_generate']+totals['neither_generate']==384
    assert totals['both_control']>0
    return dict(same_phase=proof_rows, ordinary=dict(totals), alternate_mutuals=special)


if __name__=='__main__':
    print(json.dumps(check(),ensure_ascii=False))
