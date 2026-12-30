"""Separate written values, rule-table inferences and restored calculations."""
from pathlib import Path
import json
import runpy


ROOT = Path(__file__).resolve().parents[1]
EARLY = runpy.run_path(str(ROOT/'scripts/audit-peony-wind-b1164.py'))
TRI = EARLY['TRI']
ORDER = list(TRI)


def read(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json' % n)).read_text())['data']


def change(upper,lower,line):
    bits = list(TRI[lower]+TRI[upper])
    bits[line-1] ^= 1
    names = {v:k for k,v in TRI.items()}
    return names[tuple(bits[3:])] + names[tuple(bits[:3])]


def make(upper,lower,h=0):
    a,b = ORDER[(upper-1)%8], ORDER[(lower-1)%8]
    total = upper+lower+h
    line = (total-1)%6+1
    return [a+b,total,line,change(a,b,line)]


def filter_maps():
    maps = read(1168)['computed']['survivor_maps']
    answer = {}
    tests = {
        'knocks': {'乾':1, '巽':5},
        'six_syllables': {'坤':8, '巽':5},
        'before': {'艮':7, '坤':8},
        'after': {'艮':7, '兑':2}}
    for name, labels in tests.items():
        answer[name] = [i for i,p in enumerate(maps,1)
                        if all(p[ORDER.index(k)] == v for k,v in labels.items())]
    return answer


def results():
    return dict(knocks=make(1,5,10), six_syllables=make(8,5), before=make(7,8),
                after=make(7,10), reduced_control=make(7,2))


def check(data):
    from_rule = [data['rule'][t] for t in data['tones']]
    cases = results()
    checks = dict(
        letters=data['characters'] == '今日動靜如何' and len(data['tones']) == 6,
        tones=from_rule == [1,4,3,3,1,1],
        direct=data['explicit'] == [1,None,3,3,1,1],
        infer=[d for d in range(1,5) if 1+d+3 == 8] == [from_rule[1]],
        count=(sum(from_rule[:3]),sum(from_rule[3:])) == (8,5),
        knocks=cases['knocks'] == ['乾巽',16,4,'巽巽'],
        speaking=cases['six_syllables'] == ['坤巽',13,1,'坤乾'],
        before=cases['before'] == ['艮坤',15,3,'艮艮'],
        after=cases['after'] == ['艮兑',17,5,'巽兑'],
        control=cases['reduced_control'] == ['艮兑',9,3,'艮乾'],
        trace=cases == data['results'],
        cloud=data['visible_after']['changed'] == '中□' and data['visible_after']['line'] is None,
        map_controls=filter_maps() == data['filter'] == {
            'knocks':[1,2], 'six_syllables':[1], 'before':[1,3], 'after':[1,2,3,4]},
        unchanged=all(make(8,5,t)[2] == 1 for t in [0,6,12]),
        counts=data['page_count_by_source'] == {})
    assert all(checks.values()), [k for k,v in checks.items() if not v]
    return checks


if __name__ == '__main__':
    rec = json.loads((ROOT/'docs/SPEECH-AND-SIGN-B1169.json').read_text())
    assert check(rec['data']) == rec['review']['checks']
    print('B1169', len(rec['review']['checks']), 'PASS')
