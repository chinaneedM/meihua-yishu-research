"""Check cumulative folio coverage and era/year concordance, not handwriting."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import struct


ROOT = Path(__file__).resolve().parents[1]


def cyclical(year):
    return '甲乙丙丁戊己庚辛壬癸'[(year-4) % 10] + '子丑寅卯辰巳午未申酉戌亥'[(year-4) % 12]


def image_info(path):
    payload = path.read_bytes()
    assert payload[:8] == b'\x89PNG\r\n\x1a\n'
    return dict(sha256=hashlib.sha256(payload).hexdigest(),
                pixels=list(struct.unpack('>II', payload[16:24])))


def check(d, directory=None):
    prev = json.loads((ROOT/'docs/PEONY-WIND-B1164.json').read_text())['data']
    old = runpy.run_path(str(ROOT/'scripts/audit-peony-wind-b1164.py'))['prior']()
    assert prev['prior'] == old
    old = sorted(old + [r['physical_page'] for r in prev['reads']])
    rows = d['evidence']
    current = [r['physical_page'] for r in rows]
    pdf = d['pdf']
    n = {i['physical_page']: i for i in rows}
    dates = d['dated_notices']
    checks = dict(
        pdf=pdf == prev['pdf'] and pdf['pages'] == 96,
        prior=old == list(range(1, 44)) + list(range(93, 97)),
        supplement=current == list(range(44, 93)),
        coverage=sorted(old+current) == list(range(1, 97)),
        offsets=all(r['image_footer'] == r['pdf_zero_based'] == p-1 for p, r in n.items()),
        locators=all(r['url'] == pdf['url']+'#page='+str(p) for p, r in n.items()),
        receipts=len(set(r['sha256'] for r in rows)) == 49 and all(
            len(bytes.fromhex(r['sha256'])) == 32 and r['pixels'][1] == 1370 for r in rows),
        notes=all(r['observation'] and r['anchor'] and r['limit'] for r in rows),
        kinds=all(r['classification'] == ('mixed' if p in [87,88]
                  else 'diagram' if p == 89 else 'text') for p, r in n.items()),
        total=d['totals'] == {'text':44+46, 'mixed':2, 'diagram':2+1, 'cover':1},
        counts=sum(d['totals'].values()) == 96 and d['page_count_by_source'] == {'MH-S-2835':49},
        two_notices=[t['physical_page'] for t in dates] == [83,86],
        loc=[n[t['physical_page']]['anchor'] for t in dates] == ['仲秋廿四日','九月上旬'],
        eras=[(t['era_number'],t['western_year'],t['cycle']) for t in dates] ==
              [(18,1641,'辛巳'),(19,1642,'壬午')],
        cycles=all(cyclical(t['western_year']) == t['cycle'] and
                   t['western_year']-t['era_number'] == 1623 for t in dates),
        separate='校合' in dates[1]['other'] and '校合' not in dates[0]['other'],
        uncertain=all(t['signature'] is None and t['exact_date'] is None for t in dates))
    if directory:
        checks['pdf_bytes'] = hashlib.sha256((directory/'book.pdf').read_bytes()).hexdigest() == pdf['sha256']
        checks['rendered'] = all(image_info(directory/f'new-{p}.png') ==
                                 {k:r[k] for k in ('sha256','pixels')} for p,r in n.items())
    assert all(checks.values()), [k for k,v in checks.items() if not v]
    return checks


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, help='Optional local book.pdf and new-44.png to new-92.png')
    args = parser.parse_args()
    rec = json.loads((ROOT/'docs/MANUSCRIPT-COLOPHONS-B1165.json').read_text())
    assert check(rec['data']) == rec['review']['checks']
    result = check(rec['data'], args.directory)
    print('B1165', len(result), 'PASS')
