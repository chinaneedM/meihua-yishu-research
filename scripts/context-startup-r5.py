"""One bounded exact-HEAD recovery packet; history and long pages require explicit selection."""
import argparse
import importlib.util
import json
import re
import subprocess
from pathlib import Path

from context_history import FROZEN, STATE, check_transition, digest, require, validate
from context_checkpoint import load_checkpoint, guard_transition, tree_blob, POINTER

LIMIT = 4096


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def exact(head):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "full commit required")
    require(git("rev-parse", head + "^{commit}").decode().strip() == head, "exact commit required")
    return head


def reader(head):
    return lambda path: git("show", head + ":" + path)


def wire(value):
    out = json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"
    require(len(out.encode("utf-8")) <= LIMIT, "packet exceeds 4096 UTF-8 bytes")
    return out


def p0_projection(questions):
    rows = []
    for item in questions:
        if item["status"] == "open" and item["priority"] == "P0":
            require(isinstance(item.get("question"), str) and item["question"].strip(),
                    "P0 question missing")
            rows.append({"id": item["id"], "question": item["question"]})
    require(len(rows) == len({r["id"] for r in rows}), "duplicate P0 identity")
    return rows


def pages(meta, content):
    encoded = json.dumps(content, ensure_ascii=False, separators=(",", ":"))
    result = []
    for offset in range(0, len(encoded), 512):
        end = min(offset + 512, len(encoded))
        result.append(wire({
            "schema": "MH-R5-STARTUP-PAGE-V1", "head": meta["head"],
            "state_blob": meta["state_blob"], "payload_sha256": digest(encoded.encode("utf-8")),
            "payload_codepoints": len(encoded), "offset": offset,
            "next_offset": end if end < len(encoded) else None, "chunk": encoded[offset:end],
        }))
    verify_pages(meta, encoded, result)
    return encoded, result


def verify_pages(meta, encoded, result):
    require(bool(result), "startup pages missing")
    decoded = [json.loads(p) for p in result]
    require(all(len(p.encode("utf-8")) <= LIMIT for p in result), "startup page exceeds budget")
    require(all(p["schema"] == "MH-R5-STARTUP-PAGE-V1" and p["head"] == meta["head"]
                and p["state_blob"] == meta["state_blob"]
                and p["payload_sha256"] == digest(encoded.encode("utf-8"))
                and p["payload_codepoints"] == len(encoded) for p in decoded),
            "startup page binding mismatch")
    require("".join(p["chunk"] for p in decoded) == encoded, "startup pages not lossless")
    offset = 0
    for i, item in enumerate(decoded):
        require(isinstance(item["chunk"], str) and bool(item["chunk"]), "empty startup page")
        require(item["offset"] == offset, "startup page offset mismatch")
        offset += len(item["chunk"])
        require(item["next_offset"] == (offset if i + 1 < len(decoded) else None),
                "startup continuation mismatch")
    require(offset == len(encoded), "startup page extent mismatch")


def render(meta, content, page=None):
    if page is None:
        try:
            return wire(dict(meta, **content, result="PASS"))
        except ValueError:
            pass
    encoded, chunks = pages(meta, content)
    if page is not None:
        require(0 <= page < len(chunks), "invalid startup page")
        return chunks[page]
    return wire(dict(meta, result="PAGED_REQUIRED", payload_sha256=digest(encoded.encode("utf-8")),
                     payload_codepoints=len(encoded), pages=len(chunks), retrieval="--page INDEX"))


def packet(head, page=None, history_offset=None):
    exact(head)
    read = reader(head)
    state = json.loads(read(STATE))
    checked = validate(state, read)
    # Reuse existing complete path/identity checks in memory, without re-emitting receipts.
    spec = importlib.util.spec_from_file_location("recovery_r3", Path(__file__).with_name("context-recovery-r3.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    recovery = json.loads(module.receipt(head))
    meta = {
        "schema": "MH-R5-STARTUP-V1", "head": head, "tree": recovery["tree"],
        "state_blob": recovery["bindings"][STATE], "batch": state["last_batch"]["id"],
        "audit": state["last_batch"]["public_audit"],
        "scope": "TEXT_IDENTITY_AND_RETRIEVAL_NOT_FULL_SEMANTIC_REVIEW",
    }
    if history_offset is not None:
        history = checked["archive"]
        require(0 <= history_offset < len(history), "invalid archive codepoint offset")
        end = min(history_offset + 512, len(history))
        return wire(dict(meta, schema="MH-R5-HISTORY-PAGE-V1", archive_sha256=FROZEN["sha256"],
                         offset=history_offset, next_offset=end if end < len(history) else None,
                         history_codepoints=len(history), chunk=history[history_offset:end]))
    p0 = p0_projection(json.loads(read("docs/OPEN-QUESTIONS-R1.json"))["questions"])
    require([x["id"] for x in p0] == recovery["p0_open"], "P0 projection disagrees with registry")
    content = {
        "current_task": checked["audit"]["next"], "p0_open": p0,
        "counts": {"sources": recovery["source_count"], "open_questions": recovery["open_count"],
                   "work_paths": recovery["paths_count"]},
        "history": {"path": FROZEN["path"], "sha256": FROZEN["sha256"],
                    "utf8_bytes": FROZEN["utf8_bytes"], "post_archive_audits": len(checked["chain"])},
    }
    pending = load_checkpoint(state["last_batch"]["id"], checked["audit"]["next"], read,
                              lambda path: tree_blob(git, head, path))
    if pending is not None:
        content["partial_checkpoint"] = pending
    return render(meta, content, page)


def transition(base, head):
    exact(base)
    exact(head)
    read_before, read_after = reader(base), reader(head)
    before, after = json.loads(read_before(STATE)), json.loads(read_after(STATE))
    if "next_history" not in before:
        require(git("rev-parse", base + "^{tree}").decode().strip() == FROZEN["source_tree"],
                "migration source tree mismatch")
        require(git("rev-parse", base + ":" + STATE).decode().strip() == FROZEN["source_state_blob"],
                "migration source state blob mismatch")
    checked = check_transition(before, after, read_before, read_after, base)
    lookup_before = lambda path: tree_blob(git, base, path)
    lookup_after = lambda path: tree_blob(git, head, path)
    old_pending = None
    if lookup_before(POINTER) is not None:
        old_audit = json.loads(read_before(before["last_batch"]["public_audit"]))
        old_pending = load_checkpoint(before["last_batch"]["id"], old_audit["next"], read_before, lookup_before)
    new_pending = load_checkpoint(after["last_batch"]["id"], checked["audit"]["next"], read_after, lookup_after)
    guard_transition(old_pending, new_pending, before["last_batch"]["id"], after["last_batch"]["id"], lookup_after)
    return wire({"schema": "MH-R5-TRANSITION-V1", "head": head, "base": base,
                 "result": "PASS", "scope": "LOSSLESS_ARCHIVE_AND_APPEND_ONLY_AUDIT_CHAIN"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--page", type=int)
    group.add_argument("--history-offset", type=int, help="explicit codepoint offset; at most 512 codepoints")
    group.add_argument("--check-transition", action="store_true")
    parser.add_argument("--base", help="transition comparison commit; defaults to first parent")
    args = parser.parse_args()
    require(not args.base or args.check_transition, "--base requires --check-transition")
    if args.check_transition:
        base = args.base or git("rev-parse", args.head + "^1").decode().strip()
        print(transition(base, args.head), end="")
    else:
        print(packet(args.head, args.page, args.history_offset), end="")
