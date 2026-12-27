"""Check B967 independently of calendar assumptions. Optional JPEG mode needs Pillow."""
import argparse
import hashlib
import json
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve()
AUDIT = HERE.parents[1] / "docs" / "PEONY-TIME-AND-PLACE-WITNESSES-B967.json"
compute = run_path(str(HERE.with_name("audit-leap-and-hour-controls-b965.py")))["compute"]
# Original, unscaled NDL canvas 105. Left/top of 60 x 60 windows in pixels.
WINDOWS = (
    ("194 時は□月", 2048, 2056),
    ("195 三月", 1190, 742), ("195 を三", 1190, 890),
    ("195 三爻", 512, 2056), ("194 第三", 2730, 678),
    ("195 二十五へ", 996, 550), ("195 合計二十九", 800, 1230),
    ("195 は二十九", 994, 1474), ("195 せて二十五", 1184, 1666),
    ("195 二爻", 512, 1910),
)
LEVELS = (65, 90, 110, 130, 150, 180, 200, 215)


def bands(crop, top, threshold):
    """Group adjacent rows of ink and return their weighted centres, before rounding."""
    groups = []
    for row in range(8, 53):
        weight = sum(p < threshold for p in crop[row * 60:(row + 1) * 60])
        if weight < 8:
            continue
        if not groups or groups[-1][-1][0] + 1 != row:
            groups.append([])
        groups[-1].append((row, weight))
    return [top + sum(r * w for r, w in group) / sum(w for _, w in group)
            for group in groups]


def measure(jpeg, expected_hash):
    from PIL import Image

    if hashlib.sha256(jpeg.read_bytes()).hexdigest() != expected_hash:
        raise ValueError("Supply the original NDL 911921 canvas 105 JPEG")
    with Image.open(jpeg) as im:
        assert im.size == (3840, 2852)
        page = im.convert("L")
    crops = [(page.crop((x, y, x + 60, y + 60)).tobytes(), y)
             for _, x, y in WINDOWS]
    reports = {}
    for threshold in LEVELS:
        rows = [bands(c, y, threshold) for c, y in crops]
        assert len(rows[0]) in (2, 3)
        assert [len(r) for r in rows[1:]] == [3] * 4 + [2] * 5
        reports[str(threshold)] = [[round(v, 4) for v in row] for row in rows]
    check_bands(reports)
    return reports


def check_bands(reports):
    assert set(reports) == set(map(str, LEVELS))
    assert len(reports["180"][0]) == 3
    gaps = [[], [], []]
    for level in LEVELS:
        rows = reports[str(level)]
        assert len(rows) == len(WINDOWS)
        assert len(rows[0]) in (2, 3)
        assert [len(r) for r in rows[1:]] == [3] * 4 + [2] * 5
        for i, r in enumerate(rows):
            gaps[0 if i == 0 else 1 if i <= 4 else 2].append(r[-1] - r[-2])
    target, threes, twos = gaps
    assert min(threes) <= min(target) <= max(target) <= max(threes) < min(twos)
    return [[round(min(g), 1), round(max(g), 1)] for g in gaps]


def controls():
    cases = [compute(6, m, d, 4) for m, d in ((3, 16), (2, 16), (2, 17))]
    assert [(c["upper"], c["total"], c["primary"], c["moving"], c["changed"])
            for c in cases] == [
        (25, 29, [1, 5], 5, [3, 5]),
        (24, 28, [8, 4], 4, [4, 4]),
        (25, 29, [1, 5], 5, [3, 5]),
    ]
    pairs = []
    for m in range(1, 13):
        for h in range(1, 13):
            c = compute(6, m, 16, h)
            if c["primary"] == [1, 5]:
                pairs.append([m, h, c["total"], c["moving"]])
    assert len(pairs) == 4
    assert [p for p in pairs if p[-1] == 5] == [[3, 4, 29, 5]]
    return dict(cases=cases, matches_primary=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jpeg", type=Path, help="Unmodified NDL canvas 105")
    args = parser.parse_args()
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    assert controls() == audit["numbers"]
    glyph = audit["reading"]
    assert glyph["windows"] == [list(w) for w in WINDOWS]
    spans = check_bands(glyph["centres"])
    assert spans == glyph["last_gap_ranges"]
    if args.jpeg:
        digest = audit["editions"]["s"]["images"]["105"]["sha256"]
        rows = measure(args.jpeg, digest)
        # JPEG decoder rounding can move a stroke centre by a small fraction of a pixel.
        for level, glyphs in rows.items():
            for row, expected in zip(glyphs, glyph["centres"][level]):
                assert len(row) == len(expected)
                assert all(abs(a - b) < 0.5 for a, b in zip(row, expected))
    print("B967 PASS", "original JPEG" if args.jpeg else "recorded centres", spans)


if __name__ == "__main__":
    main()
