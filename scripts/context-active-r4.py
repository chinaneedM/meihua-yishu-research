"""Exact-HEAD bounded current-task projection; never substitutes semantic review."""
import argparse
import hashlib
import json
import re
import subprocess
import unittest

LIMIT = 4096
STATE = "docs/PROJECT-CURRENT-STATE-R1.json"
BOUNDARY = " 保留旧主线与完整未决"

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])

def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def split(state, audit):
    full = state["next"]
    batch = state["last_batch"]["id"]
    require(audit["batch"] == batch, "active audit batch mismatch")
    summary, task = audit["summary"], audit["next"]
    require(all(isinstance(x, str) and x.strip() for x in (full, summary, task)),
            "missing active text")
    active = summary + " " + task
    require(full.startswith(active), "active audit prefix mismatch")
    history = full[len(active):]
    require(not history or history.startswith(BOUNDARY), "unexpected history boundary")
    require(active + history == full, "lossless split mismatch")
    return active, history, task

def encode(result):
    out = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    require(len((out + "\n").encode("utf-8")) <= LIMIT, "projection exceeds byte budget")
    return out

def projection(head):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "full commit required")
    require(git("rev-parse", head + "^{commit}").decode().strip() == head, "not exact head")
    def read(path):
        return json.loads(git("show", head + ":" + path))
    state = read(STATE)
    path = state["last_batch"]["public_audit"]
    require(isinstance(path, str) and path.startswith("docs/") and path.endswith(".json"),
            "invalid active audit path")
    active, history, task = split(state, read(path))
    full = state["next"]
    return encode({
        "schema": "MH-R4-ACTIVE-PROJECTION-V1", "head": head,
        "state_blob": git("rev-parse", head + ":" + STATE).decode().strip(),
        "audit_blob": git("rev-parse", head + ":" + path).decode().strip(),
        "batch": state["last_batch"]["id"], "audit": path,
        "next_sha256": sha(full), "next_utf8_bytes": len(full.encode("utf-8")),
        "active_sha256": sha(active), "active_codepoints": len(active),
        "history_sha256": sha(history), "history_codepoints": len(history),
        "current_task": task, "result": "PASS",
        "scope": "EXACT_TEXT_PROJECTION_NOT_SEMANTIC_OBLIGATION_REVIEW"
    })

class Tests(unittest.TestCase):
    def setUp(self):
        self.audit = {"batch": "B1", "summary": "本批", "next": "下一批"}
        self.active = "本批 下一批"
        self.history = BOUNDARY + "：旧事项😀"
        self.state = {"last_batch": {"id": "B1"}, "next": self.active + self.history}
    def test_lossless(self):
        self.assertEqual(split(self.state, self.audit), (self.active, self.history, "下一批"))
    def test_no_history(self):
        self.state["next"] = self.active
        self.assertEqual(split(self.state, self.audit)[1], "")
    def test_wrong_batch(self):
        self.audit["batch"] = "B2"
        with self.assertRaises(ValueError):
            split(self.state, self.audit)
    def test_wrong_prefix(self):
        self.audit["next"] = "其他"
        with self.assertRaises(ValueError):
            split(self.state, self.audit)
    def test_wrong_boundary(self):
        self.state["next"] = self.active + " 不明义务"
        with self.assertRaises(ValueError):
            split(self.state, self.audit)
    def test_budget(self):
        self.assertLessEqual(len((encode({"x":"梅"*1000})+"\n").encode()), LIMIT)
        with self.assertRaises(ValueError):
            encode({"x":"梅"*2000})

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful():
        raise SystemExit(1)
    print(projection(args.head))
