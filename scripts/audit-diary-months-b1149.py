"""Recompute civil labels. No assumption about observability or divination."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = '甲乙丙丁戊己庚辛壬癸'
Z = '子丑寅卯辰巳午未申酉戌亥'
CYCLE = [G[i % 10]+Z[i % 12] for i in range(60)]
KR = [v.translate(str.maketrans(G+Z, '갑을병정무기경신임계'+'자축인묘진사오미신유술해')) for v in CYCLE]


def check(a):
    rows = a['months']
    heads = [dt.date.fromisoformat(r['date']) for r in rows]
    end = dt.date.fromisoformat(a['next_year']['date'])
    def label(date):
        return CYCLE[(date.toordinal()+1721425+49) % 60]
    def month(m, d):
        return label(heads[m-1]+dt.timedelta(days=d-1))
    def days(seq):
        return [seq[i:i+2] for i in range(0, len(seq), 2)]
    pair, mismatch, missing = 0, [], []
    for item in a['collation']:
        m = item['month']
        zh = {d: tag for _, d, tag in item['original']}
        ko = {d: CYCLE[KR.index(tag)] for _, d, tag in item['translation']}
        assert len(zh) == len(item['original']) and len(ko) == len(item['translation'])
        assert sorted(ko) == list(range(1, rows[m-1]['length']+1))
        assert all(ko[d] == t for d, t in zh.items())
        pair += len(zh)
        for d, tag in ko.items():
            if d not in zh:
                missing.append([m,d,tag])
            exp = month(m, d)
            if tag != exp:
                mismatch.append([m,d,tag,exp,(CYCLE.index(tag)-CYCLE.index(exp)) % 60])
    checks = {
        'size': len(rows) == 12 and sum(r['length'] for r in rows) == 354,
        'continuity': all((v-u).days == r['length'] for u,v,r in zip(heads,heads[1:]+[end],rows)),
        'anchor': heads[7] == dt.date(1774,9,6) and heads[1] == dt.date(1774,3,12),
        'heads': all(label(d) == r['diary'] == r['annual'] for d,r in zip(heads,rows)),
        'court': all(label(heads[int(m)-1]) == t for m,t in a['court_heads'].items()),
        'cross_year': label(end) == a['next_year']['court'] == '己酉',
        'month5': days(a['month5_prior']) == [month(5,d) for d in range(1,31)],
        'pairs': pair == 88,
        'gap': missing == [[7,6,'丁巳']],
        'anomalies': mismatch == a['disagreements'] and len(mismatch) == 4,
        'offset': all(m == 9 and 10 <= d <= 13 and k == 50 for m,d,_,_,k in mismatch),
        'court_days': all(month(9,int(k)) == v for k,v in a['court_sep'].items()),
    }
    assert all(checks.values()), checks
    return checks


if __name__ == '__main__':
    path = ROOT / 'docs/CALENDAR-DIARY-MONTHS-B1149.json'
    print(check(json.loads(path.read_text())['data']))
