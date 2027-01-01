"""Check B1314 references, optionally rescan locally supplied page transcriptions."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parents[1]
words = runpy.run_path(str(root / "scripts/check-qian-static-b1282.py"))["L"]
audit = json.loads((root / "docs/BLOOD-IN-SIX-LINES-B1314.json").read_text())["data"]


def titles(h):
    cold = ["九" if bit == "1" else "六" for bit in words[h]]
    result = ["初" + cold[0]] + [cold[i] + "一二三四五"[i] for i in range(1, 5)]
    result.append("上" + cold[5])
    if h in ("乾", "坤"):
        result.append("用" + cold[0])
    return result


def verify(pages=None):
    table = audit["index"]
    assert len(table) == 64 and table.keys() == words.keys()
    assert len({v["source"] for v in table.values()}) == 64
    hits = {(h, n): (p, t, ln) for h, n, p, t, ln in audit["hits"]}
    assert len(hits) == len(audit["hits"]) == 6
    if pages is not None:
        assert pages.keys() == table.keys()
    for h, item in table.items():
        pos = titles(h)
        assert pos == item["positions"]
        assert len(pos) == len(item["lines"])
        assert sorted(set(item["lines"])) == item["lines"]
        if pages is not None:
            texts = pages[h]
            assert len(texts) == len(pos)
            pairs = [p + "：" + t for p, t in zip(pos, texts)]
            assert hashlib.sha256("\n".join(pairs).encode()).hexdigest() == item["sha256"]
            for n, text in enumerate(texts, 1):
                assert ("血" in text) == ((h, n) in hits)
                if "血" in text:
                    assert text == hits[h, n][1]
    for (h, n), (p, text, ln) in hits.items():
        assert p == titles(h)[n-1] and 1 <= n <= 6
        assert "血" in text and table[h]["lines"][n-1] == ln
    assert sorted(n for _, n in hits) == [4, 4, 6, 6, 6, 6]
    assert [h for (h, n), (_, t, _) in hits.items() if "无血" in t] == ["归妹"]


if __name__ == "__main__":
    content = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) == 2 else None
    verify(content)
    print("B1314 PASS 64/384+2", "full rescan" if content else "index only")
