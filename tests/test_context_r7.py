import unittest
from context_budget_r7 import ResearchBudget


class RegularWork(unittest.TestCase):
    def test_replay_and_continue(self):
        b = ResearchBudget()
        lengths = (4041, 2223, 329, 358, 311, 1102, 1385, 341, 378)
        for size in lengths:
            self.assertEqual(len(b.prepare('x' * size)), size)
        self.assertEqual((b.total, b.groups), (10468, 9))
        for _ in range(6):
            if b.check_due:
                b.checked()
            b.prepare("a" * 4096)
        self.assertGreater(b.total, 32768)
        b.checked()
        self.assertEqual(b.prepare("下一批"), "下一批".encode())

    def test_checkpoint_by_volume_and_count(self):
        for size, n in ((4096, 4), (1, 24)):
            b = ResearchBudget()
            for _ in range(n):
                b.prepare("a" * size)
            self.assertTrue(b.check_due)
            with self.assertRaises(RuntimeError):
                b.prepare("pending")
            b.checked()
            b.prepare("ok")
            self.assertEqual((b.total, b.groups), (n * size + 2, n + 1))

    def test_unknown_and_stop(self):
        b = ResearchBudget()
        b.observe_unknown()
        self.assertTrue(b.check_due)
        b.checked()
        self.assertEqual(b.unknown, 1)
        b.prepare("ready")
        b.stopped = True
        b.checked()
        with self.assertRaisesRegex(RuntimeError, "manual stop"):
            b.prepare("new work")

    def test_exact_utf8_and_no_truncation(self):
        b = ResearchBudget()
        body = "易" * 1365 + "\n"
        self.assertEqual(len(b.prepare(body)), 4096)
        refused = b.prepare(body + "x")
        self.assertEqual(refused, b'{"error":"OVER_BUDGET"}\n')
        self.assertEqual(b.total, 4096 + len(refused))
