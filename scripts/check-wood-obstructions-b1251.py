"""B1251: inspect all wood-body cases; proposed rules are controls only."""
from pathlib import Path
import runpy
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
prior = runpy.run_path(str(ROOT / 'scripts/check-wealth-day-overlap-b1245.py'))


def audit():
    c = Counter()
    rows = []
    for name, line, body, slots, supporters, targets, elements in prior['structures']():
        if body not in '震巽':
            continue
        c['wood'] += 1
        if not supporters:
            continue
        assert set(supporters) == {'坎'}
        metal = [g for g in slots if g in '乾兌']
        c['water'] += 1
        if not metal:
            continue
        c['water_and_metal'] += 1
        c[''.join(g for g in '乾兌' if g in metal)] += 1
        nums = [{'乾':1,'兌':2}[g] for g in metal]
        priority = [slots[j] for j in ([0,2,1,3] if line <= 3 else [0,1,2,3]) if slots[j] in '乾兌']
        tier = next([g for g in group if g in '乾兌'] for group in [slots[:1],slots[1:3],slots[3:]] if any(g in '乾兌' for g in group))
        c['first_tier_ambiguous'] += int(len(set(tier)) > 1)
        assert {'乾':1,'兌':2}[priority[0]]==max(nums)
        rows.append([name,line,body,''.join(slots),''.join(metal),nums[0],max(nums),sum(nums),sum(set(nums)),''.join(tier),priority[0]])
    return {'counts':dict(c),'rows':rows}


if __name__=='__main__':
    out=audit()
    assert out==prior['data'](1251)['data']['enumeration']
    print(out['counts'])
