"""Check image identity, table encoding and a previously verified calendar contrast."""
from pathlib import Path
import json
from hashlib import sha256
import argparse

ROOT = Path(__file__).resolve().parents[1]


def record(n):
    return json.loads(next((ROOT/'docs').glob('*-B%d.json'%n)).read_text())


def check(d,folder=None):
    k = d['keio']
    prior = record(959)
    calendar = record(1019)['calculation']
    inc = calendar['data'][1]
    n = {r['physical_page']:r['sha256'] for r in record(1165)['data']['evidence']}
    tests = dict(
        count=len(k)==5 and [r['page'] for r in k] == [37,38,39,40,41],
        last_shots=[r['service'].split('/')[-1] for r in k] ==
                   ['037-1.tif','037-2.tif','038.tif','039.tif','040.tif'],
        last_views=k[0]['sha256']!=k[1]['sha256'] and d['same_chart']==[37,38],
        hash_comparison=all(prior['image_index']['k'+str(r['page'])]['sha256']==r['sha256'] for r in k[:2]),
        old_manifest=record(954)['assets']['files']['f7']['sha256']==d['manifest']['sha256'],
        n_pages=d['n_checks']=={str(p):n[p] for p in [57,87,88,89]},
        diagram=[r[0] for r in d['N87']]==list('乾兑离震巽坎艮坤') and
                [r[1] for r in d['N87']]==list(range(1,9)) and
                ''.join(r[2] for r in d['N87'])=='金金火木木水土土',
        k_diagram=d['K37_38']==d['N87'],
        season=d['N88_terms']==['春','夏','土用','秋','冬'],
        printed=(inc['month'],inc['day'],inc['branch'],inc['ke'])==('十年闰二月',27,'午',7),
        contrast=d['comparison_days']==calendar['month_and_term_held_fixed']==[26,28] and
                 d['comparison_days'][0]<inc['day']<d['comparison_days'][1],
        residual=[r['until_li'] for r in calendar['data']]==[18,18,19,18],
        counts=d['page_count_by_source']=={} and d['remaining_witness_image'] is None)
    if folder:
        manifest=json.loads((folder/'kt.json').read_text())['sequences'][0]['canvases']
        tests['canvas']=len(manifest)==41 and sha256((folder/'kt.json').read_bytes()).hexdigest()==d['manifest']['sha256']
        tests['files']=all(manifest[r['page']-1]['images'][0]['resource']['service']['@id']==r['service']
                           and sha256((folder/('k%d.jpg'%r['page'])).read_bytes()).hexdigest()==r['sha256'] for r in k)
    assert all(tests.values()), [k for k,v in tests.items() if not v]
    return tests


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--directory',type=Path)
    args=parser.parse_args()
    rec=record(1175)
    assert check(rec['data'])==rec['review']['checks']
    print('B1175',len(check(rec['data'],args.directory)),'PASS')
