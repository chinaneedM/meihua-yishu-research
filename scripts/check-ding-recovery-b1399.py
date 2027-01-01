"""Rebuild the six structural fields from the six lines only. Bit 0 is the bottom line."""
from itertools import combinations
import json
from pathlib import Path


def compute():
    fields = "名火风恒互上"
    # Upper Li 101, lower Xun 110 with the bottom at the right.
    ding, heng, sheng = 0b101110, 0b001110, 0b000110
    rows = {}
    for base in range(64):
        mutual = {(base >> 1) & 7, (base >> 2) & 7}
        for line in range(1, 7):
            changed = base ^ (1 << (line - 1))
            flags = (base == ding, base >> 3 == 5, base & 7 == 6,
                     changed == heng, mutual == {7, 3}, line == 6)
            rows[base, line] = {tag for tag, ok in zip(fields, flags) if ok}
    assert len(rows) == 384
    assert rows[sheng, 4] == set("风恒")
    assert rows[ding, 6] == set(fields)
    counts = {}
    for length in range(7):
        for group in combinations(fields, length):
            mask = set(group)
            counts["".join(group)] = sum(mask <= row for row in rows.values())
    minimal = [s for s, n in counts.items()
               if n == 1 and all(counts[s.replace(c, "")] > 1 for c in s)]
    assert len(counts) == 64
    assert minimal == ["名恒", "名上", "火恒", "恒上", "火风上", "风恒互"]
    return counts, minimal


if __name__ == "__main__":
    doc = Path(__file__).resolve().parents[1] / "docs" / "DING-WITHOUT-THE-NAME-B1399.json"
    stored = json.loads(doc.read_text(encoding="utf-8"))["data"]
    counts, minimal = compute()
    assert (counts, minimal) == (stored["counts"], stored["minimal"])
    print("PASS B1399: 384 combinations, 64 masks, six minimal sets")
