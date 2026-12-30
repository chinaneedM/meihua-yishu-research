"""Preserve record headings. Do not convert a night watch to a modern civil date."""
import json
import runpy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def datafile(name):
    return json.loads((ROOT/'docs'/name).read_text())['data']


def check(d):
    days=datafile('GIMYO-CORRECTION-B1160.json')['derived']['days']
    project=datafile('GIMYO-NEW-MOONS-B1161.json')['impact']
    events=d['events']
    def tag(day):
        return next(g for m,k,_,g in days if k==day and m==3)
    targets=[r for r in project if r['A'] in [[3,9],[3,10]]]
    source=json.loads((ROOT/'docs/SOURCE-REGISTRY-R1.json').read_text())['sources']
    refs={r['id']:r['title'] for r in source if r['id'] in ['MH-S-0939','MH-S-0940']}
    num=runpy.run_path(str(ROOT/'scripts/audit-shuntian-joseon-b1154.py'))['number']
    checks=dict(
        frames=len(d['images'])==len({x['sha256'] for x in d['images']})==3,
        corrected_scope=d['months']==[2,3] and d['rituals_in_order']==['寒食','清明'],
        headings=[tag(9),tag(10)]==['己丑','庚寅'],
        actors=[e[1] for e in events]==['王','世子','王'],
        titles=[e[0] for e in events]==[9,9,10],
        locations=len({e[2] for e in events})==3,
        time_layer=events[1][3:5]==['三更二点','四更一点'] and events[2][3]=='四更',
        not_converted=all(e[-1] is None for e in events),
        mappings=[r['B'] for r in targets]==[[3,8],[3,9]],
        chen=[num(4,3,k,5) for k in (9,8)]==[[8,5,3],[7,4,2]],
        unresolved=d['old_page'] is None and d['cause'] is None,
        refs=refs==d['ref_fix'] and '乡城异岁' in refs['MH-S-0939'] and '历志' in refs['MH-S-0940'])
    assert all(checks.values()),checks
    return checks


if __name__=='__main__':
    record=json.loads((ROOT/'docs/GIMYO-OBSERVANCE-B1162.json').read_text())
    assert check(record['data'])==record['review']['checks']
    print('B1162 PASS',len(record['review']['checks']))
