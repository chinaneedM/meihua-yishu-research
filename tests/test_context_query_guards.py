"""Query disclosure and wire-budget regressions using only synthetic records."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "context-query-r3.py"
SPEC = importlib.util.spec_from_file_location("context_query_r3", SCRIPT)
query = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(query)
HEAD, BLOB = "a" * 40, "b" * 40
HISTORY = ('HISTORY_SENTINEL汉😀"\\\n\t\x00' * 700) + "末"
ROWS = {
    "source": {"id": "S1", "title": "来源🌸", "kind": "fixture", "date": "2026-01-01",
               "progress_B001": HISTORY, "private_note": {"history": HISTORY}},
    "question": {"id": "Q1", "topic": "测试", "question": "当前问题？", "status": "open",
                 "priority": "P0", "progress_B001": HISTORY, "unknown_metadata": HISTORY},
    "case": {"id": "C1", "title": "案例", "source_id": "S1", "progress_B001": HISTORY},
}
STATE = {"next": HISTORY, "last_batch": {"id": "B1"}, "empty": "", "null": None}


def source_wire(**kwargs):
    return query.render_query(HEAD, "source", BLOB, {"S1": ROWS["source"]},
                              "S1", "progress_B001", **kwargs)


def decode_lines(wire):
    return [json.loads(line) for line in wire.decode("utf-8").splitlines()]


class SelectionTests(unittest.TestCase):
    def test_state_requires_exact_field(self):
        with self.assertRaisesRegex(ValueError, "state requires"):
            query.select("state", STATE)
        with self.assertRaisesRegex(ValueError, "does not accept id"):
            query.select("state", STATE, "S1", "next")
        self.assertEqual(query.select("state", STATE, field="next"), HISTORY)

    def test_ledgers_require_exact_identity(self):
        for kind, row in ROWS.items():
            for ident in (None, "", "missing", "*", row["id"] + "*"):
                with self.subTest(kind=kind, ident=ident), self.assertRaises(ValueError):
                    query.select(kind, {row["id"]: row}, ident)

    def test_inventory_is_disabled_even_with_exact_identity_or_field(self):
        for kind, row in ROWS.items():
            for field in (None, "id"):
                with self.subTest(kind=kind, field=field), self.assertRaisesRegex(ValueError, "inventory disabled"):
                    query.select(kind, {row["id"]: row}, row["id"], field, fields=True)
        with self.assertRaises(ValueError):
            query.select("state", STATE, field="last_batch", fields=True)

    def test_default_is_fixed_scalar_whitelist_without_history(self):
        expected = {
            "source": {"id": "S1", "title": "来源🌸", "kind": "fixture", "date": "2026-01-01"},
            "question": {"id": "Q1", "topic": "测试", "question": "当前问题？", "status": "open", "priority": "P0"},
            "case": {"id": "C1", "title": "案例", "source_id": "S1"},
        }
        for kind, row in ROWS.items():
            with self.subTest(kind=kind):
                result = query.select(kind, {row["id"]: row}, row["id"])
                self.assertEqual(result, expected[kind])
                self.assertNotIn("HISTORY_SENTINEL", query.encode(result))
                self.assertNotIn("progress_B001", result)

    def test_nested_metadata_cannot_smuggle_history_into_default(self):
        row = dict(ROWS["source"], title={"progress_B001": HISTORY})
        with self.assertRaisesRegex(ValueError, "must be scalar"):
            query.select("source", {"S1": row}, "S1")
        self.assertEqual(query.select("source", {"S1": row}, "S1", "title"), row["title"])

    def test_unknown_or_pattern_fields_do_not_enumerate_keys(self):
        for field in ("missing", "progress_*", "*", "", "id,title"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "^unknown field$"):
                query.select("source", {"S1": ROWS["source"]}, "S1", field)

    def test_exact_fields_preserve_empty_null_and_history(self):
        self.assertEqual(query.select("state", STATE, field="empty"), "")
        self.assertIsNone(query.select("state", STATE, field="null"))
        self.assertEqual(query.select("source", {"S1": ROWS["source"]}, "S1", "progress_B001"), HISTORY)

    def test_duplicate_or_mismatched_identity_fails(self):
        with self.assertRaises(ValueError):
            query.index_rows([ROWS["source"], ROWS["source"]])
        with self.assertRaises(ValueError):
            query.select("source", {"different": ROWS["source"]}, "different")


class PagingTests(unittest.TestCase):
    def test_explicit_history_roundtrip_with_utf8_escaping_and_bindings(self):
        offset, chunks, count = 0, [], 0
        payload = query.encode(HISTORY)
        while offset is not None:
            wire = source_wire(offset=offset)
            self.assertLessEqual(len(wire), 4096)
            page, = decode_lines(wire)
            for key, value in {"head": HEAD, "blob": BLOB, "id": "S1", "kind": "source",
                               "field": "progress_B001", "selection": "EXACT_FIELD",
                               "payload_sha256": query.sha(payload), "total_codepoints": len(payload)}.items():
                self.assertEqual(page[key], value)
            self.assertEqual(page["offset"], offset)
            self.assertEqual(page["end"], offset + len(page["chunk"]))
            self.assertEqual(page["chunk"], payload[offset:page["end"]])
            self.assertEqual(page["next_offset"], page["end"] if page["end"] < len(payload) else None)
            chunks.append(page["chunk"])
            offset = page["next_offset"]
            count += 1
        self.assertGreater(count, 2)
        self.assertEqual("".join(chunks), payload)
        self.assertEqual(json.loads("".join(chunks)), HISTORY)

    def test_exact_pages_match_offsets(self):
        first, = decode_lines(source_wire(pages=[0]))
        second, = decode_lines(source_wire(pages=[1]))
        self.assertEqual(source_wire(pages=[0]), source_wire(offset=0))
        self.assertEqual(source_wire(pages=[1]), source_wire(offset=first["next_offset"]))
        self.assertEqual(second["offset"], first["end"])

    def test_total_budget_covers_all_serialized_pages_and_newlines(self):
        with self.assertRaisesRegex(ValueError, "total byte budget"):
            source_wire(pages=[0, 1])
        wire = source_wire(pages=[0, 1], output_budget=8192)
        self.assertEqual(len(decode_lines(wire)), 2)
        self.assertGreater(len(wire), 4096)
        self.assertLessEqual(len(wire), 8192)
        self.assertTrue(all(len(line) <= 4096 for line in wire.splitlines(keepends=True)))
        self.assertEqual(source_wire(pages=[0, 1], output_budget=len(wire)), wire)
        with self.assertRaises(ValueError):
            source_wire(pages=[0, 1], output_budget=len(wire) - 1)

    def test_page_selection_and_budget_values_fail_closed(self):
        for pages in ([], [-1], [0, 0], [1, 0], [0, 1, 2], [True], [1.0], ["0"], [10**9]):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                source_wire(pages=pages)
        for budget in (0, -1, 8193, True, 4096.0):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                source_wire(output_budget=budget)
        for offset in (-1, len(query.encode(HISTORY)), True):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                source_wire(offset=offset)
        with self.assertRaises(ValueError):
            source_wire(offset=0, pages=[0])

    def test_exact_utf8_wire_boundary_includes_newline(self):
        for value in ("a" * 4087, "梅" * 1362 + "a"):
            with self.subTest(multibyte=value.startswith("梅")):
                self.assertEqual(len(query.serialize_response([{"x": value}])), 4096)
                with self.assertRaisesRegex(ValueError, "page exceeds"):
                    query.serialize_response([{"x": value + "a"}], output_budget=8192)
        with self.assertRaises(ValueError):
            query.serialize_response([{"x": '\\"\n\t' * 600}])
        with self.assertRaises(ValueError):
            query.serialize_response([])

    def test_oversized_metadata_is_not_truncated(self):
        with self.assertRaisesRegex(ValueError, "metadata or first codepoint"):
            query.make_page(HEAD, "source", BLOB, "x" * 4096, None, False, "[]", query.sha("[]"), 0)

    def test_validation_detects_page_binding_corruption(self):
        original = query.make_page
        for key, value in (("head", "c" * 40), ("payload_sha256", "0" * 64), ("next_offset", 0)):
            def changed(*args, **kwargs):
                page = original(*args, **kwargs)
                page[key] = value
                return page
            with self.subTest(key=key), mock.patch.object(query, "make_page", side_effect=changed):
                with self.assertRaises(ValueError):
                    query.verify_roundtrip(HEAD, "source", BLOB, "S1", "progress_B001", False, HISTORY)


class CLITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="context-query-fixture-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.repo = Path(cls.temp.name)
        (cls.repo / "docs").mkdir()
        cls.env = dict(os.environ)
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
            cls.env.pop(key, None)
        for kind, (path, key) in query.FILES.items():
            value = STATE if key is None else {key: [ROWS[kind]]}
            (cls.repo / path).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        for args in (("init", "--quiet"), ("add", "docs"),
                     ("-c", "user.name=Query fixture", "-c", "user.email=query@example.invalid",
                      "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Synthetic query fixture")):
            subprocess.run(["git", *args], cwd=cls.repo, env=cls.env, check=True, capture_output=True)
        cls.head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=cls.repo, env=cls.env).decode().strip()

    def run_cli(self, *args, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), "--head", self.head, *args],
                              cwd=self.repo, env=self.env if env is None else env,
                              capture_output=True, timeout=20)

    def test_broad_queries_and_unknown_fields_have_no_stdout(self):
        calls = [("--kind", "state"), ("--kind", "state", "--field", "missing")]
        for kind, row in ROWS.items():
            calls.extend([("--kind", kind), ("--kind", kind, "--id", row["id"], "--fields"),
                          ("--kind", kind, "--id", row["id"], "--field", "missing")])
        for args in calls:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"HISTORY_SENTINEL", result.stderr)
                self.assertNotIn(b"unknown_metadata", result.stderr)

    def test_default_exact_record_projects_without_history(self):
        for kind, row in ROWS.items():
            with self.subTest(kind=kind):
                result = self.run_cli("--kind", kind, "--id", row["id"])
                self.assertEqual(result.returncode, 0, result.stderr)
                page, = decode_lines(result.stdout)
                self.assertEqual(page["selection"], "SAFE_FIELDS_V1")
                self.assertIsNone(page["next_offset"])
                self.assertEqual(json.loads(page["chunk"]), query.select(kind, {row["id"]: row}, row["id"]))
                self.assertNotIn(b"HISTORY_SENTINEL", result.stdout)

    def test_explicit_history_is_paged_and_never_auto_drained(self):
        args = ("--kind", "source", "--id", "S1", "--field", "progress_B001")
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        page, = decode_lines(result.stdout)
        self.assertIsNotNone(page["next_offset"])
        self.assertLessEqual(len(result.stdout), 4096)
        second = self.run_cli(*args, "--page", "1")
        legacy = self.run_cli(*args, "--offset", str(page["next_offset"]))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout, legacy.stdout)

    def test_batch_failure_never_emits_a_successful_first_page(self):
        args = ("--kind", "source", "--id", "S1", "--field", "progress_B001")
        for extra in (("--pages", "0", "1"), ("--pages", "0", "999", "--output-budget", "8192"),
                      ("--page", "0", "--output-budget", "1")):
            with self.subTest(extra=extra):
                result = self.run_cli(*args, *extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
        result = self.run_cli(*args, "--pages", "0", "1", "--output-budget", "8192")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(decode_lines(result.stdout)), 2)
        self.assertLessEqual(len(result.stdout), 8192)

    def test_validate_and_legacy_verify_emit_only_the_same_summary(self):
        results = [self.run_cli(flag) for flag in ("--verify", "--validate")]
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertLessEqual(len(result.stdout), 4096)
            summary, = decode_lines(result.stdout)
            self.assertEqual(summary["result"], "PASS")
            self.assertEqual(summary["counts"], {"state": 4, "source": 1, "question": 1, "case": 1})
            self.assertGreater(summary["pages_checked"], summary["items_checked"])
            self.assertLessEqual(summary["max_page_bytes_including_newline"], 4096)
            self.assertNotIn(b"HISTORY_SENTINEL", result.stdout)
        self.assertEqual(results[0].stdout, results[1].stdout)

    def test_stdout_uses_measured_utf8_despite_environment_encoding(self):
        result = self.run_cli("--kind", "source", "--id", "S1", env=dict(self.env, PYTHONIOENCODING="ascii"))
        self.assertEqual(result.returncode, 0, result.stderr)
        page, = decode_lines(result.stdout)
        self.assertEqual(json.loads(page["chunk"])["title"], "来源🌸")
        self.assertLessEqual(len(result.stdout), 4096)

    def test_help_explains_migration_and_fixed_budgets(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        for fragment in (b"Migration", b"--fields inventories are disabled", b"--output-budget",
                         b"4096", b"8192", b"progress_B", b"--verify"):
            self.assertIn(fragment, result.stdout)


if __name__ == "__main__":
    unittest.main()
