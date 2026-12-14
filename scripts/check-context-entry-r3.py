"""Verify the short R1 entrance and exact archived policy, not research validity."""
import subprocess
import sys
import unittest

ENTRY = "docs/PROJECT-CONTINUITY-PROTOCOL-R1.md"
ARCHIVE = "docs/PROJECT-CONTINUITY-PROTOCOL-R1-ARCHIVE-20261214.md"
ARCHIVE_BLOB = "a910ea511ba4ea95c19f2be81d5d9feb17823763"
LIMIT = 4096
MARKERS = ("MH-ACTIVE-GOVERNANCE-END", ARCHIVE.rsplit("/", 1)[1],
           "PROJECT-CONTINUITY-PROTOCOL-R2.md", "完整NEXT", "P0",
           "软件冻结", "固定启动语", "当前专项", "私人", "证据")

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])

def check(data, archive_blob):
    if len(data) > LIMIT:
        raise ValueError("entry exceeds byte budget")
    text = data.decode("utf-8")
    if not all(marker in text for marker in MARKERS):
        raise ValueError("entry missing required marker")
    if archive_blob != ARCHIVE_BLOB:
        raise ValueError("archive differs from baseline blob")
    return len(data)

class NegativeTests(unittest.TestCase):
    def setUp(self):
        self.valid = " ".join(MARKERS).encode("utf-8")
    def test_valid(self):
        self.assertEqual(check(self.valid, ARCHIVE_BLOB), len(self.valid))
    def test_oversize_utf8(self):
        with self.assertRaises(ValueError):
            check(self.valid + "汉".encode("utf-8") * LIMIT, ARCHIVE_BLOB)
    def test_missing_marker(self):
        with self.assertRaises(ValueError):
            check(self.valid.replace(b"MH-ACTIVE-GOVERNANCE-END", b""), ARCHIVE_BLOB)
    def test_wrong_archive(self):
        with self.assertRaises(ValueError):
            check(self.valid, "0" * 40)
    def test_invalid_utf8(self):
        with self.assertRaises(UnicodeDecodeError):
            check(self.valid + b"\xff", ARCHIVE_BLOB)

if __name__ == "__main__":
    head = sys.argv[1]
    if git("rev-parse", head + "^{commit}").decode().strip() != head:
        raise ValueError("exact full commit required")
    data = git("show", head + ":" + ENTRY)
    archive_blob = git("rev-parse", head + ":" + ARCHIVE).decode().strip()
    size = check(data, archive_blob)
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromTestCase(NegativeTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    print(f"ENTRY_PASS bytes={size} archive_blob={archive_blob} head={head}")
