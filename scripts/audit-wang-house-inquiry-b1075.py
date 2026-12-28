"""Reproduce the household controls. Optional --images H.pdf W.pdf needs PyMuPDF."""
import argparse
import hashlib


def components(rows, threshold):
    # Eight neighbors, unmodified pixels, no filling gaps or skeleton fitting.
    dark = {(x,y) for y,row in enumerate(rows) for x,p in enumerate(row) if p < threshold}
    groups = []
    while dark:
        island = [dark.pop()]
        for x,y in island:
            for i,j in product(range(x-1,x+2),range(y-1,y+2)):
                if (i,j) in dark:
                    dark.remove((i,j))
                    island.append((i,j))
        if len(island) >= 25:
            xs,ys = zip(*island)
            groups.append([len(island),min(xs),min(ys),max(xs)+1,max(ys)+1])
    return sorted(groups,reverse=True)


def compare_images(paths,d):
    import fitz

    def read(pdf,n):
        item, = pdf[n-1].get_images()
        image = fitz.Pixmap(pdf,item[0])
        if image.n != 1 or image.alpha:
            raise ValueError('Expected single channel grayscale')
        return image

    def crop(image,box):
        x,y,r,b = box
        data = image.samples
        return [data[i*image.stride+x:i*image.stride+r] for i in range(y,b)]

    prior = load(1074)
    for k,path in zip('HW',paths):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != d['witnesses'][k]['sha256']:
            raise ValueError('Different PDF: '+k)
        with fitz.open(path) as doc:
            c = prior['crops'][k]
            rows = crop(read(doc,c['pdf_page']),c['xyxy'])
            if hashlib.sha256(b''.join(rows)).hexdigest() != c['sha256_of_grayscale_row_major']:
                raise ValueError('Different crop: '+k)
            if k == 'W':
                continue
            bands = []
            for y,row in enumerate(rows,c['xyxy'][1]):
                if sum(p < 114 for p in row) >= 3:
                    if not bands or y-bands[-1][1] > 5:
                        bands.append([y,y])
                    bands[-1][1] = y
            if bands != prior['static_detail']['H51inkRowsInclusive']:
                raise ValueError('H51 bands')
            images = {n:read(doc,n) for n in (54,56)}
            g = d['glyphs']
            for key,box in g['boxes'].items():
                rows = crop(images[int(key[1:3])],box)
                for threshold in (1,65,129,192):
                    if components(rows,threshold) != g['components'][key][str(threshold)]:
                        raise ValueError((key,threshold))
    print('B1074 crops and H51 bands, B1075 8 glyphs x 4 thresholds PASS')
from itertools import product
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'


def load(n):
    path, = DOCS.glob(f'*-B{n}.json')
    return json.loads(path.read_bytes())


def main():
    checks = 0

    def check(ok, label):
        nonlocal checks
        if not ok:
            raise ValueError(label)
        checks += 1
    d = load(1075)

    v = d['verification']
    w = d['witnesses']
    for k,x in w.items():
        if k == 'T':
            check(x['manifest_sha256'] == load(1058)['witnesses']['T']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'SD':
            check(x['source'] == 'MH-S-0157' and 'XYXKRMHYS/chapter/1mmjr2mzx338z' in x['url'], k)
            check(x['kind'] == 'web_transcription' and 'images' not in x, k)
        elif k in ('D','S'):
            if k == 'S' and int(d['batch'][1:]) >= 1069:
                check(x['manifest_sha256'] == load(1068)['witnesses']['S']['manifest_sha256'], 'S')
                for n,r in x['images'].items():
                    check(r['canvas'].endswith('/'+n) and f'/R{int(n):07d}/' in r['url'], n)
                    check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
                continue
            prev = load(984 if k == 'D' else 986)['witnesses'][k.lower()]
            check(x['manifest_sha256'] == prev['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r == prev['images'][n], (k,n))
        elif k == 'm':
            check(x['manifest_sha256'] == load(991)['witnesses']['m']['manifest_sha256'], k)
            for n,r in x['images'].items():
                check(r['canvas'].endswith('/p'+n) and f'THKK-22644-{int(n):04d}.tif/' in r['url'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0 and min(r['wh']) > 0, n)
        elif 'pdf_identity_from' in x:
            y = load(int(x['pdf_identity_from'][1:]))['witnesses'][k]
            check(all(x[j] == y[j] for j in ('source','url','sha256','bytes','pages')), k)
            check(list(map(int,x['images'])) == x['viewed'], k)
            for n,r in x['images'].items():
                check(f"/page{n}-{r['wh'][0]}px-" in r['url'] and int(n) <= x['pages'], n)
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif 'file_url' in x and 'images' in x:
            for n,r in x['images'].items():
                check(len(bytes.fromhex(r['sha256'])) == 32 and r['bytes'] > 0, n)
        elif k == 'H1':
            f = load(964)['originals'][0]
            check([x[j] for j in ('source','url','sha256','bytes','pages')] ==
                  [f[j] for j in ('source','file_url','sha256','bytes','pdf_pages')], k)
        else:
            y = load(1060 if k == 'E' else 1062)['witnesses'][k]
            check(x == {**y, 'viewed':x['viewed']} and max(x['viewed']) <= x['pages'], k)
    check(len(w) == d['ledger']['updated_sources'] + d['ledger']['new_sources'], 'sources')
    check(len(d['new_views']) == d['ledger']['new_page_coverage'], 'views')
    check(d['linked_questions'] == list(d['question_updates']), 'questions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images',nargs=2,metavar=('H_PDF','W_PDF'))
    args = parser.parse_args()
    if args.images:
        compare_images(args.images,d)
    g = d['glyphs']
    check(len(g['boxes']) == len(g['components']) == 8, 'samples')
    for k,table in g['components'].items():
        check(sorted(map(int,table)) == [1,65,129,192], k)
        for parts in table.values():
            check(len(parts) == (2 if 'two' in k else 1) and min(z[0] for z in parts) >= 25, k)
    status = d['witness_status']
    check(status['H56'] in d['text']['H56c10–11'] and '？' in status['H56'], 'open reading')
    check(status['W97'] in d['text']['W97c2–3'], 'W')
    check(status['SD_B1074'] == load(1074)['witnesses']['SD']['house'], 'SD')
    check(status['initial_stroke'] is status['direction_of_change'] is None, 'ink history')
    check('午時起屋者' in d['question']['H55c6'] and '同時王姓之家起造' in d['question']['H56c3'], 'roles')
    check('全卦六卦之成數' in d['text']['W96c8–9'], 'Tian')
    lib = runpy.run_path(str(HERE/'audit-household-month-b962.py'))
    z = d['test']
    for row,st in zip(z['rows'],[4,6,21,31]):
        check(row['strokes'] == st and row['upper_sum'] == 3+12+1+st, st)
        check(all(row[k] == x for k,x in lib['cast'](12,st).items()), st)
        check(row['total'] == 23+st, st)
        check(sum(row['primary']+row['inner']+row['changed']) == row['six_sum'], st)
    check([(r['total'],r['six_sum']) for r in z['rows']] == [(27,22),(29,29),(44,31),(54,39)], 'contrast')
    sums = [lib['layout']([4,3],i)['six_sum'] for i in range(1,7)]
    check(sums == z['wang_hold_main'] == [25,19,22,25,19,20], 'Feng')
    check(27 not in sums and sums.count(22) == 1, 'line change')
    hits = {'22':[], '27':[]}
    count = 0
    for u,l,line in product(range(1,9),range(1,9),range(1,7)):
        a0 = lib['layout']([u,l],line)
        t = str(a0['six_sum'])
        count += 1
        if t in hits and ([u,l] == [4,3] or sorted(a0['inner']) == [2,5] or a0['changed'] == [4,4]):
            hits[t].append([[u,l],line,a0['inner'],a0['changed']])
    check(count == 384 and hits == z['partial_matches'], 'all single moving lines')
    check(all(p != [4,3] and y != [4,4] for p,j,h,y in hits['27']), 'no Feng or Zhen')
    check(z['inquiry_hour'] is z['elapsed_from_request'] is z['outcome_observed'] is None, 'unknowns')
    check(not d['ledger']['new_cases'] and not d['new_views'], 'reread')
    print(d['batch'], 'PASS', checks, 'checks')
    if v['checks'] and checks != v['checks']:
        raise ValueError((checks, v['checks']))


if __name__ == '__main__':
    main()
