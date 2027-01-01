"""Measure B1256 on three locally supplied 500px previews. Requires Pillow."""
import hashlib
import json
import sys
from itertools import groupby
from pathlib import Path

# Coordinates are half open. Do not use on differently scaled images.
WINDOWS = [
    (63, 393, 449, 174, 320), (63, 290, 349, 174, 325),
    (62, 280, 338, 174, 328), (62, 183, 237, 174, 328),
    (62, 80, 136, 174, 330), (64, 391, 444, 180, 330),
]


def measure(files):
    from PIL import Image
    pages = {}
    hashes = {}
    for i, path in zip((62, 63, 64), files, strict=True):
        hashes[i] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        with Image.open(path) as im:
            if im.width != 500:
                raise ValueError("Expected 500px previews")
            pages[i] = im.convert('L')
    results = []
    for page, left, right, top, bottom in WINDOWS:
        gray = pages[page].load()
        samples = {}
        for threshold in (80, 128, 180):
            scan = []
            for y in range(top, bottom):
                line = ''.join('1' if gray[x, y] < threshold else '0'
                               for x in range(left, right))
                gap = max(map(len, line.strip('0').split('1')))
                scan.append((line.count('1'), gap, y))
            peaks = [max(group) for ok, group in groupby(scan, key=lambda r: r[0] > 25) if ok]
            if len(peaks) != 6:
                raise ValueError((page, left, peaks))
            samples[threshold] = {'y': [r[2] for r in peaks], 'gap': [r[1] for r in peaks]}
        results.append(samples)
    return dict(sha256=hashes, windows=WINDOWS, samples=results)


if __name__ == '__main__':
    print(json.dumps(measure(sys.argv[1:])))
