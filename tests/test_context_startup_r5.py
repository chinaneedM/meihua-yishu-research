"""Output boundaries and corruption cases for the derived R5 recovery packet."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("startup_r5", ROOT / "scripts/context-startup-r5.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.meta = {"head": "a" * 40, "state_blob": "b" * 40}

    def test_byte_boundaries_include_newline(self):
        for size in (4095, 4096, 4097):
            value = {"x": "a" * (size - 9)}
            if size <= 4096:
                self.assertEqual(len(m.wire(value).encode()), size)
            else:
                with self.assertRaises(ValueError):
                    m.wire(value)

    def test_unicode_and_json_escaping_are_measured(self):
        self.assertLessEqual(len(m.wire({"x": "梅" * 1200}).encode()), 4096)
        for text in ("梅" * 1400, "\x00" * 700, "😀" * 1100):
            with self.assertRaises(ValueError):
                m.wire({"x": text})

    def test_inline_task_is_complete(self):
        result = json.loads(m.render(self.meta, {"current_task": "实际下一任务"}))
        self.assertEqual(result["result"], "PASS")
        self.assertEqual(result["current_task"], "实际下一任务")

    def test_long_task_requires_pages_without_preview(self):
        content = {"current_task": "梅😀\n\"\\" * 1000, "p0_open": []}
        result = json.loads(m.render(self.meta, content))
        self.assertEqual(result["result"], "PAGED_REQUIRED")
        self.assertNotIn("current_task", result)
        output = [m.render(self.meta, content, i) for i in range(result["pages"])]
        encoded = "".join(json.loads(x)["chunk"] for x in output)
        self.assertEqual(json.loads(encoded), content)
        m.verify_pages(self.meta, encoded, output)

    def test_invalid_page_index_fails(self):
        for page in (-1, 100):
            with self.assertRaises(ValueError):
                m.render(self.meta, {"current_task": "短任务"}, page)

    def test_corrupted_page_bindings_offsets_and_content_fail(self):
        encoded, output = m.pages(self.meta, {"current_task": "梅😀" * 2000})
        for key, value in [("head", "c" * 40), ("state_blob", "d" * 40),
                           ("payload_sha256", "0" * 64), ("offset", 1),
                           ("next_offset", None), ("chunk", "伪造")]:
            changed = list(output)
            first = json.loads(changed[0])
            first[key] = value
            changed[0] = m.wire(first)
            with self.subTest(key=key), self.assertRaises(ValueError):
                m.verify_pages(self.meta, encoded, changed)

    def test_missing_reordered_duplicate_pages_fail(self):
        encoded, output = m.pages(self.meta, {"current_task": "梅" * 2000})
        for altered in ([], output[:-1], output[::-1], output + output[-1:]):
            with self.assertRaises(ValueError):
                m.verify_pages(self.meta, encoded, altered)

    def test_p0_projection_omits_progress_without_losing_question(self):
        rows = [{"id": "Q1", "priority": "P0", "status": "open", "question": "完整问题😀",
                 "progress_B1": "大段旧记录" * 1000},
                {"id": "Q2", "priority": "P1", "status": "open", "question": "非P0"},
                {"id": "Q3", "priority": "P0", "status": "closed", "question": "已关闭"}]
        self.assertEqual(m.p0_projection(rows), [{"id": "Q1", "question": "完整问题😀"}])

    def test_missing_or_duplicate_p0_questions_fail(self):
        item = {"id": "Q1", "priority": "P0", "status": "open", "question": "完整问题"}
        with self.assertRaises(ValueError):
            m.p0_projection([item, item])
        for bad in (None, "", {}, []):
            with self.assertRaises(ValueError):
                m.p0_projection([dict(item, question=bad)])

    def test_long_p0_is_paged_not_truncated(self):
        question = "长问题😀" * 1500
        content = {"current_task": "当前任务", "p0_open": [{"id": "Q1", "question": question}]}
        info = json.loads(m.render(self.meta, content))
        self.assertEqual(info["result"], "PAGED_REQUIRED")
        raw = "".join(json.loads(m.render(self.meta, content, i))["chunk"] for i in range(info["pages"]))
        self.assertEqual(json.loads(raw)["p0_open"][0]["question"], question)


if __name__ == "__main__":
    unittest.main()
