"""Pinned-data regressions for NEXT migration; never emit historical payloads."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import context_history as history


PINNED = {
    "schema": "MH-NEXT-HISTORY-R5-V1",
    "path": "docs/history/PROJECT-NEXT-THROUGH-B948.txt",
    "source_head": "474efeb917304f1368886ce26990ff0522eb9285",
    "source_tree": "c6085aeb1163d7707f19d372fb36d38b517b96c8",
    "source_state_blob": "a3f5164b0bdc01a0eefab1b965fa1e93a60aabb4",
    "through_batch": "B948",
    "sha256": "1afd4b1ef328cb4a480a03b5794c90ac070fa690015b848c38070a75e29ff10e",
    "utf8_bytes": 2298643,
    "codepoints": 932342,
}
BASE_AUDIT = "docs/LEARNING-NAME-THREE-WITNESS-COLLATION-B948.json"
BASE_AUDIT_SHA256 = "d841f4ebc6e90f0db1efbe667b2f3e9ffab5144f5cbd9e072dc8ee8bc15af8a4"
LEDGERS = (
    "docs/SOURCE-REGISTRY-R1.json",
    "docs/OPEN-QUESTIONS-R1.json",
    "docs/CASE-REGISTRY-R1.json",
)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def wire(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class HistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = PINNED["source_head"]
        cls.baseline = json.loads(git("show", source + ":" + history.STATE))
        cls.original_next = cls.baseline["next"].encode("utf-8")
        cls.baseline_files = {
            path: git("show", source + ":" + path)
            for path in (*LEDGERS, BASE_AUDIT)
        }
        cls.baseline_audit = json.loads(cls.baseline_files[BASE_AUDIT])

    def migration(self):
        after = copy.deepcopy(self.baseline)
        after["next"] = self.baseline_audit["summary"] + " " + self.baseline_audit["next"]
        after["next_history"] = dict(PINNED, audit_chain=[])
        after["current_work_files"].append(PINNED["path"])
        files = dict(self.baseline_files)
        files[PINNED["path"]] = self.original_next
        return after, files

    def transition(self, before, after, old_files, new_files, base_head=None):
        return history.check_transition(
            before, after, old_files.__getitem__, new_files.__getitem__,
            base_head or PINNED["source_head"],
        )

    def successor(self, before, old_files, batch="B949"):
        after, files = copy.deepcopy(before), dict(old_files)
        path = "docs/TEST-NEXT-" + batch + ".json"
        audit = {"batch": batch, "summary": "后继核证", "next": "逐页审读，保留未决😀",
                 "evidence": "unchanged"}
        files[path] = wire(audit)
        after["last_batch"].update(id=batch, public_audit=path)
        after["next"] = audit["summary"] + " " + audit["next"]
        after["next_history"]["audit_chain"].append({
            "batch": batch, "audit": path,
            "active_sha256": sha(after["next"].encode("utf-8")),
            "audit_sha256": sha(files[path]),
        })
        return after, files

    def write_fixture(self, root, state, files):
        for path, raw in dict(files, **{history.STATE: wire(state)}).items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)

    def test_frozen_provenance_matches_real_git_source(self):
        self.assertEqual(history.FROZEN, PINNED)
        self.assertEqual(history.BASE_AUDIT, BASE_AUDIT)
        self.assertEqual(history.BASE_AUDIT_SHA256, BASE_AUDIT_SHA256)
        source = PINNED["source_head"]
        self.assertEqual(git("rev-parse", source + "^{tree}").decode().strip(), PINNED["source_tree"])
        self.assertEqual(git("rev-parse", source + ":" + history.STATE).decode().strip(),
                         PINNED["source_state_blob"])
        self.assertEqual(sha(self.original_next), PINNED["sha256"])
        self.assertEqual(len(self.original_next), PINNED["utf8_bytes"])
        self.assertEqual(len(self.original_next.decode("utf-8")), PINNED["codepoints"])
        self.assertEqual(sha(self.baseline_files[BASE_AUDIT]), BASE_AUDIT_SHA256)

    def test_real_migration_is_byte_exact_and_current_task_is_complete(self):
        state, files = self.migration()
        result = self.transition(self.baseline, state, self.baseline_files, files)
        self.assertTrue(result["archive"].encode("utf-8") == self.original_next,
                        "historical NEXT bytes were not preserved")
        self.assertTrue(result["active"] == state["next"], "active NEXT changed")
        self.assertTrue(result["audit"]["next"] == self.baseline_audit["next"],
                        "current task or inherited reminders changed")
        self.assertEqual(result["chain"], [])
        self.assertNotIn("next_history", self.baseline)
        self.assertLess(len(state["next"].encode("utf-8")), 4096)

    def test_missing_malformed_and_extra_manifest_fields_fail(self):
        for kind in ("missing", "null", "extra", "missing_field"):
            with self.subTest(kind=kind):
                state, files = self.migration()
                if kind == "missing":
                    del state["next_history"]
                elif kind == "null":
                    state["next_history"] = None
                elif kind == "extra":
                    state["next_history"]["extra"] = True
                else:
                    del state["next_history"]["source_head"]
                with self.assertRaises(ValueError):
                    history.validate(state, files.__getitem__)

    def test_wrong_source_and_unsafe_archive_paths_fail(self):
        variants = [(key, "0" * 40) for key in
                    ("source_head", "source_tree", "source_state_blob")]
        variants += [("path", path) for path in
                     ("/tmp/history.txt", "docs/../history.txt", "docs/x:y.txt", "docs\\x.txt")]
        variants += [("utf8_bytes", str(PINNED["utf8_bytes"]))]
        for key, value in variants:
            with self.subTest(field=key):
                state, files = self.migration()
                state["next_history"][key] = value
                with self.assertRaises(ValueError):
                    history.validate(state, files.__getitem__)

    def test_truncated_extended_and_synchronously_forged_archive_fail(self):
        for mode in ("truncated", "newline", "forged"):
            with self.subTest(mode=mode):
                state, files = self.migration()
                raw = self.original_next[:-1] if mode == "truncated" else self.original_next + b"\n"
                if mode == "forged":
                    raw = self.original_next.decode("utf-8")[:-1].encode("utf-8")
                    state["next_history"].update(sha256=sha(raw), utf8_bytes=len(raw),
                                                 codepoints=len(raw.decode("utf-8")))
                files[PINNED["path"]] = raw
                with self.assertRaises(ValueError):
                    history.validate(state, files.__getitem__)

    def test_missing_archive_and_nonbyte_reader_fail(self):
        state, files = self.migration()
        del files[PINNED["path"]]
        with self.assertRaises(KeyError):
            history.validate(state, files.__getitem__)
        files[PINNED["path"]] = self.original_next.decode("utf-8")
        with self.assertRaises(ValueError):
            history.validate(state, files.__getitem__)

    def test_active_task_mismatch_and_unsafe_audit_paths_fail(self):
        for mode in ("truncate_task", "old_history", "wrong_batch", "unsafe_path"):
            with self.subTest(mode=mode):
                state, files = self.migration()
                if mode == "truncate_task":
                    state["next"] = state["next"][:-1]
                elif mode == "old_history":
                    state["next"] += self.baseline["next"]
                elif mode == "wrong_batch":
                    state["last_batch"]["id"] = "B949"
                else:
                    state["last_batch"]["public_audit"] = "docs/../audit.json"
                with self.assertRaises(ValueError):
                    history.validate(state, files.__getitem__)

    def test_migration_allows_only_three_designated_state_fields(self):
        for mutation in ("addition", "policy"):
            with self.subTest(mutation=mutation):
                state, files = self.migration()
                if mutation == "addition":
                    state["unexpected_migration_field"] = "changed"
                else:
                    state["execution_policy"]["preserve_historical_next"] = False
                with self.assertRaisesRegex(ValueError, "unrelated state"):
                    self.transition(self.baseline, state, self.baseline_files, files)

    def test_migration_preserves_existing_work_path_order_and_identity(self):
        for mutation in ("remove", "reorder", "duplicate"):
            with self.subTest(mutation=mutation):
                state, files = self.migration()
                paths = state["current_work_files"]
                if mutation == "remove":
                    del paths[0]
                elif mutation == "reorder":
                    paths[0], paths[1] = paths[1], paths[0]
                else:
                    paths.append(paths[0])
                with self.assertRaisesRegex(ValueError, "work paths"):
                    self.transition(self.baseline, state, self.baseline_files, files)

    def test_migration_preserves_ledger_and_audit_bytes(self):
        for path in (*LEDGERS, BASE_AUDIT):
            with self.subTest(path=path):
                state, files = self.migration()
                files[path] += b"\n"
                with self.assertRaises(ValueError):
                    self.transition(self.baseline, state, self.baseline_files, files)

    def test_migration_rejects_wrong_base_and_new_research_batch(self):
        state, files = self.migration()
        with self.assertRaisesRegex(ValueError, "pinned source HEAD"):
            self.transition(self.baseline, state, self.baseline_files, files, "0" * 40)
        successor, successor_files = self.successor(state, files)
        with self.assertRaisesRegex(ValueError, "must not add a research batch"):
            self.transition(self.baseline, successor, self.baseline_files, successor_files)

    def test_valid_successive_batches_preserve_append_only_chain(self):
        state, files = self.migration()
        self.transition(state, copy.deepcopy(state), files, dict(files))
        for batch in ("B949", "B950"):
            successor, new_files = self.successor(state, files, batch)
            result = self.transition(state, successor, files, new_files)
            self.assertEqual(result["chain"][-1]["batch"], batch)
            self.assertTrue(result["archive"].encode("utf-8") == self.original_next)
            state, files = successor, new_files
        self.assertEqual(len(state["next_history"]["audit_chain"]), 2)

    def test_migrated_state_cannot_delete_manifest_or_revert_to_legacy(self):
        state, files = self.migration()
        legacy = copy.deepcopy(self.baseline)
        with self.assertRaisesRegex(ValueError, "manifest required"):
            self.transition(state, legacy, files, self.baseline_files)

    def test_chain_requires_latest_entry_and_unique_ordered_batches(self):
        state, files = self.migration()
        current, current_files = self.successor(state, files)
        broken = copy.deepcopy(current)
        broken["next_history"]["audit_chain"] = []
        with self.assertRaisesRegex(ValueError, "latest audit missing"):
            history.validate(broken, current_files.__getitem__)
        broken = copy.deepcopy(current)
        broken["next_history"]["audit_chain"] *= 2
        with self.assertRaises(ValueError):
            history.validate(broken, current_files.__getitem__)
        for batch in ("B947", "B948", "B0949", "B９４９", "B0"):
            with self.subTest(batch=batch):
                broken, broken_files = self.successor(state, files, batch)
                with self.assertRaises(ValueError):
                    history.validate(broken, broken_files.__getitem__)
        later, later_files = self.successor(state, files, "B950")
        out_of_order, out_of_order_files = self.successor(later, later_files, "B949")
        with self.assertRaises(ValueError):
            history.validate(out_of_order, out_of_order_files.__getitem__)

    def test_historical_audit_binds_all_bytes_and_active_text(self):
        state, files = self.migration()
        current, current_files = self.successor(state, files)
        path = current["last_batch"]["public_audit"]
        tampered_files = dict(current_files)
        audit = json.loads(tampered_files[path])
        audit["evidence"] = "changed outside summary and next"
        tampered_files[path] = wire(audit)
        with self.assertRaisesRegex(ValueError, "audit bytes changed"):
            history.validate(current, tampered_files.__getitem__)
        broken = copy.deepcopy(current)
        broken["next_history"]["audit_chain"][0]["active_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "audit text changed"):
            history.validate(broken, current_files.__getitem__)

    def test_synchronized_historical_audit_and_hash_rewrite_fails_transition(self):
        state, files = self.migration()
        current, current_files = self.successor(state, files)
        tampered, tampered_files = copy.deepcopy(current), dict(current_files)
        path = current["last_batch"]["public_audit"]
        audit = json.loads(tampered_files[path])
        audit["evidence"] = "rewritten"
        tampered_files[path] = wire(audit)
        tampered["next_history"]["audit_chain"][0]["audit_sha256"] = sha(tampered_files[path])
        history.validate(tampered, tampered_files.__getitem__)
        with self.assertRaisesRegex(ValueError, "chain must append"):
            self.transition(current, tampered, current_files, tampered_files)

    def test_baseline_audit_cannot_be_rewritten_after_migration(self):
        state, files = self.migration()
        changed_files = dict(files)
        audit = json.loads(changed_files[BASE_AUDIT])
        audit["next"] += "未经授权替换"
        changed_files[BASE_AUDIT] = wire(audit)
        changed = copy.deepcopy(state)
        changed["next"] = audit["summary"] + " " + audit["next"]
        with self.assertRaisesRegex(ValueError, "baseline audit changed"):
            self.transition(state, changed, files, changed_files)

    def test_refresh_appends_one_reference_and_is_idempotent(self):
        state, files = self.migration()
        with tempfile.TemporaryDirectory(prefix="mh-next-r5-") as temp:
            root = Path(temp)
            self.write_fixture(root, state, files)
            self.assertEqual(history.refresh(root)["post_archive_audits"], 0)
            for batch, expected_count in (("B949", 1), ("B950", 2)):
                before = json.loads((root / history.STATE).read_bytes())
                ready, new_files = self.successor(before, files, batch)
                ready["next_history"]["audit_chain"].pop()
                ready["next"] = before["next"]
                self.write_fixture(root, ready, new_files)
                receipt = history.refresh(root)
                after_raw = (root / history.STATE).read_bytes()
                after = json.loads(after_raw)
                self.assertEqual(receipt["post_archive_audits"], expected_count)
                self.assertEqual(after["last_batch"]["id"], batch)
                self.assertLess(receipt["next_utf8_bytes"], 4096)
                self.transition(before, after, files, new_files)
                history.refresh(root)
                self.assertTrue((root / history.STATE).read_bytes() == after_raw,
                                "repeating refresh changed the state or appended again")
                files = new_files

    def test_refresh_rejects_old_batches_and_errors_without_writing(self):
        state, files = self.migration()
        for mode in ("old_batch", "missing_audit", "tampered_archive", "missing_manifest"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix="mh-next-r5-") as temp:
                root = Path(temp)
                broken, broken_files = copy.deepcopy(state), dict(files)
                if mode == "old_batch":
                    broken, broken_files = self.successor(state, files, "B947")
                    broken["next_history"]["audit_chain"] = []
                elif mode == "missing_audit":
                    broken["last_batch"]["public_audit"] = "docs/missing.json"
                elif mode == "tampered_archive":
                    broken_files[PINNED["path"]] += b"\n"
                else:
                    del broken["next_history"]
                self.write_fixture(root, broken, broken_files)
                before_raw = (root / history.STATE).read_bytes()
                with self.assertRaises((ValueError, FileNotFoundError)):
                    history.refresh(root)
                self.assertTrue((root / history.STATE).read_bytes() == before_raw,
                                "failed refresh wrote partial changes")


if __name__ == "__main__":
    unittest.main()
