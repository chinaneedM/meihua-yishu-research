"""The unfinished package locator is bounded and never upgrades completion."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from context_checkpoint import POINTER, load_checkpoint, guard_transition, tree_blob


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.path = "docs/research/B952-TEST.md"
        self.obj = dict(schema="MH-WORK-PACKAGE-CHECKPOINT-V1", status="PARTIAL",
                        last_completed_batch="B951", package="B952",
                        note_path=self.path, note_blob="a" * 40)
        self.blobs = {POINTER: "b" * 40, self.path: "a" * 40}
        self.raw = None

    def load(self, batch="B951", task="B952推进任务"):
        return load_checkpoint(batch, task,
                               lambda p: self.raw if self.raw is not None else json.dumps(self.obj).encode(),
                               self.blobs.get)

    def test_absent_legacy_pointer(self):
        self.blobs.pop(POINTER)
        self.assertIsNone(self.load())

    def test_valid_locator_does_not_read_note(self):
        def read(path):
            self.assertEqual(path, POINTER)
            return json.dumps(self.obj).encode()
        value = load_checkpoint("B951", "B952推进", read, self.blobs.get)
        self.assertEqual(value["status"], "PARTIAL")
        self.assertEqual(value["path"], self.path)
        self.assertEqual(value["note_blob"], "a" * 40)

    def test_invalid_manifest_fields(self):
        for k, val in [("status", "DONE"), ("schema", "wrong"), ("package", "B950"), ("last_completed_batch", "B950"),
                       ("last_completed_batch", "B950"), ("note_path", "../x.md"),
                       ("note_blob", "c" * 40), ("note_blob", None)]:
            with self.subTest(k=k, val=val):
                old = self.obj[k]
                self.obj[k] = val
                with self.assertRaises(ValueError):
                    self.load()
                self.obj[k] = old
        self.obj["extra"] = "x"
        with self.assertRaises(ValueError):
            self.load()

    def test_active_partial_checkpoint_keeps_previous_completed_batch(self):
        self.obj["last_completed_batch"] = "B951"
        value = load_checkpoint("B952", "继续核验B952", lambda p: json.dumps(self.obj).encode(),
                                self.blobs.get)
        self.assertEqual(value["package"], "B952")

    def test_legacy_self_anchored_partial_checkpoint_is_read_only_compatible(self):
        self.obj["last_completed_batch"] = "B952"
        value = load_checkpoint("B952", "继续核验B952", lambda p: json.dumps(self.obj).encode(),
                                self.blobs.get)
        self.assertEqual(value["package"], "B952")

    def test_task_prefix_may_include_a_single_summary(self):
        value = self.load(task="继续核验B952剩余事项：保留旧证据")
        self.assertEqual(value["package"], "B952")

    def test_task_with_multiple_batch_targets_is_rejected(self):
        with self.assertRaises(ValueError):
            self.load(task="B952完成后继续B953")

    def test_missing_note_or_wrong_task(self):
        with self.assertRaises(ValueError):
            self.load(task="B953下一任务")
        self.blobs.pop(self.path)
        with self.assertRaises(ValueError):
            self.load()

    def test_oversize_and_duplicate_key(self):
        self.raw = b" " * 1025
        with self.assertRaises(ValueError):
            self.load()
        self.raw = b'{"status":"DONE","status":"PARTIAL"}'
        with self.assertRaises(ValueError):
            self.load()

    def test_transition_protects_old_note(self):
        old = self.load()
        with self.assertRaises(ValueError):
            guard_transition(old, None, "B951", "B951", self.blobs.get)
        guard_transition(old, old, "B951", "B951", self.blobs.get)
        guard_transition(old, None, "B951", "B952", self.blobs.get)
        self.blobs.pop(self.path)
        with self.assertRaises(ValueError):
            guard_transition(old, None, "B951", "B952", self.blobs.get)

    def test_tree_lookup_rejects_symlink_and_ambiguous(self):
        self.assertIsNone(tree_blob(lambda *a: b"", "x", self.path))
        entry = ("100644 blob " + "a"*40 + "\t" + self.path + "\0").encode()
        self.assertEqual(tree_blob(lambda *a: entry, "x", self.path), "a"*40)
        for raw in (entry + entry, entry.replace(b"100644", b"120000")):
            with self.assertRaises(ValueError):
                tree_blob(lambda *a: raw, "x", self.path)
