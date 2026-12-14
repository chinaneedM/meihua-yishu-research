"""Verify the short R1 entrance and exact archived policy, not research validity."""
import argparse
import re
import subprocess
import sys
import unittest

ENTRY = "docs/PROJECT-CONTINUITY-PROTOCOL-R1.md"
ARCHIVE = "docs/PROJECT-CONTINUITY-PROTOCOL-R1-ARCHIVE-20261214.md"
ARCHIVE_BLOB = "a910ea511ba4ea95c19f2be81d5d9feb17823763"
GOVERNANCE_LOG = "docs/CONTEXT-GOVERNANCE-R3-IMPLEMENTATION.md"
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

def check_history(old, new):
    if not old:
        raise ValueError("empty governance history baseline")
    if not new.startswith(old):
        raise ValueError("governance history modified or removed; append a correction instead")
    new.decode("utf-8")
    return len(new) - len(old)

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.old = "旧记录：失败\n".encode("utf-8")
    def test_unchanged(self):
        self.assertEqual(check_history(self.old, self.old), 0)
    def test_append(self):
        extra = "勘误：已修正\n".encode("utf-8")
        self.assertEqual(check_history(self.old, self.old + extra), len(extra))
    def test_edit(self):
        with self.assertRaises(ValueError):
            check_history(self.old, "旧记录：成功\n".encode("utf-8"))
    def test_delete(self):
        with self.assertRaises(ValueError):
            check_history(self.old, self.old[:-1])
    def test_prepend(self):
        with self.assertRaises(ValueError):
            check_history(self.old, b"new\n" + self.old)
    def test_empty_baseline(self):
        with self.assertRaises(ValueError):
            check_history(b"", self.old)
    def test_invalid_suffix(self):
        with self.assertRaises(UnicodeDecodeError):
            check_history(self.old, self.old + b"\xff")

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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("head")
    parser.add_argument("--base", help="exact comparison commit; default first parent")
    args = parser.parse_args()
    head = args.head
    if not re.fullmatch(r"[0-9a-f]{40}", head) or git("rev-parse", head + "^{commit}").decode().strip() != head:
        raise ValueError("exact full commit required")
    base = args.base or git("rev-parse", head + "^1").decode().strip()
    if not re.fullmatch(r"[0-9a-f]{40}", base) or git("rev-parse", base + "^{commit}").decode().strip() != base:
        raise ValueError("exact comparison commit required")
    appended = check_history(git("show", base + ":" + GOVERNANCE_LOG),
                             git("show", head + ":" + GOVERNANCE_LOG))
    data = git("show", head + ":" + ENTRY)
    archive_blob = git("rev-parse", head + ":" + ARCHIVE).decode().strip()
    size = check(data, archive_blob)
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls)
                               for cls in (NegativeTests, HistoryTests))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print(f"ENTRY_PASS bytes={size} archive_blob={archive_blob} head={head}")
    print(f"GOVERNANCE_HISTORY_PASS base={base} head={head} appended_bytes={appended} cases=7")
