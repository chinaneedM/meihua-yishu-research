"""Exact-HEAD bounded current-task projection; never substitutes semantic review."""
import argparse
import hashlib
import json
import re
import subprocess
import unittest

from context_history import validate as validate_history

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

def task_pages(meta, task):
    # Fixed codepoint chunks, reduced if JSON escaping/UTF-8 exceeds the budget.
    pages = []
    offset = 0
    while offset < len(task):
        size = min(512, len(task) - offset)
        while size:
            end = offset + size
            page = {
                "schema": "MH-R4-TASK-PAGE-V1", "head": meta["head"],
                "audit_blob": meta["audit_blob"], "task_sha256": sha(task),
                "offset": offset, "next_offset": end if end < len(task) else None,
                "task_codepoints": len(task), "chunk": task[offset:end]
            }
            try:
                wire = encode(page)
                break
            except ValueError:
                size //= 2
        require(size > 0, "cannot encode task page")
        pages.append(wire)
        offset = end
    decoded = [json.loads(p) for p in pages]
    require("".join(p["chunk"] for p in decoded) == task, "task page reconstruction mismatch")
    require(all(p["offset"] == sum(len(q["chunk"]) for q in decoded[:i])
                and p["next_offset"] == (decoded[i+1]["offset"] if i+1 < len(decoded) else None)
                for i, p in enumerate(decoded)), "task page offset mismatch")
    return pages

def render_task(meta, task, page_index=None):
    if page_index is None:
        try:
            return encode(dict(meta, current_task=task, result="PASS"))
        except ValueError:
            pass
    pages = task_pages(meta, task)
    if page_index is not None:
        require(0 <= page_index < len(pages), "invalid task page index")
        return pages[page_index]
    return encode(dict(meta, result="PAGED_REQUIRED", task_sha256=sha(task),
                       task_codepoints=len(task), task_utf8_bytes=len(task.encode("utf-8")),
                       task_pages=len(pages), retrieval="--task-page INDEX (zero-based)"))

def projection(head, page_index=None):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "full commit required")
    require(git("rev-parse", head + "^{commit}").decode().strip() == head, "not exact head")
    def read(path):
        return json.loads(git("show", head + ":" + path))
    state = read(STATE)
    path = state["last_batch"]["public_audit"]
    require(isinstance(path, str) and path.startswith("docs/") and path.endswith(".json"),
            "invalid active audit path")
    if "next_history" in state:
        checked = validate_history(state, lambda name: git("show", head + ":" + name))
        active, history, task = checked["active"], checked["archive"], checked["audit"]["next"]
    else:
        active, history, task = split(state, read(path))
    full = state["next"]
    return render_task({
        "schema": "MH-R4-ACTIVE-PROJECTION-V1", "head": head,
        "state_blob": git("rev-parse", head + ":" + STATE).decode().strip(),
        "audit_blob": git("rev-parse", head + ":" + path).decode().strip(),
        "batch": state["last_batch"]["id"], "audit": path,
        "next_sha256": sha(full), "next_utf8_bytes": len(full.encode("utf-8")),
        "active_sha256": sha(active), "active_codepoints": len(active),
        "history_sha256": sha(history), "history_codepoints": len(history),
        "scope": "EXACT_TEXT_PROJECTION_NOT_SEMANTIC_OBLIGATION_REVIEW"
    }, task, page_index)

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

    def test_paged_task(self):
        meta = {"head": "a"*40, "audit_blob": "b"*40}
        task = ('梅😀"\\\n' * 1000) + "末"
        manifest = json.loads(render_task(meta, task))
        self.assertEqual(manifest["result"], "PAGED_REQUIRED")
        self.assertNotIn("current_task", manifest)
        pages = [json.loads(render_task(meta, task, i)) for i in range(manifest["task_pages"])]
        self.assertEqual("".join(p["chunk"] for p in pages), task)
        self.assertEqual(manifest["task_sha256"], sha(task))
        self.assertEqual(pages[-1]["next_offset"], None)
        with self.assertRaises(ValueError):
            render_task(meta, task, manifest["task_pages"])
        with self.assertRaises(ValueError):
            render_task(meta, task, -1)
    def test_inline_task(self):
        meta = {"head": "a"*40, "audit_blob": "b"*40}
        receipt = json.loads(render_task(meta, "下一批"))
        self.assertEqual(receipt["result"], "PASS")
        self.assertEqual(receipt["current_task"], "下一批")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    parser.add_argument("--task-page", type=int, help="zero-based exact task page index")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful():
        raise SystemExit(1)
    print(projection(args.head, args.task_page))
