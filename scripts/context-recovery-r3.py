"""Read-only exact-commit recovery receipt; never replaces source reading."""
import argparse
import hashlib
import json
import re
import subprocess

from context_history import validate as validate_history

STATE = "docs/PROJECT-CURRENT-STATE-R1.json"
QUESTIONS = "docs/OPEN-QUESTIONS-R1.json"
SOURCES = "docs/SOURCE-REGISTRY-R1.json"
BINDINGS = (
    STATE, QUESTIONS, SOURCES, "docs/CASE-REGISTRY-R1.json",
    "docs/PROJECT-CHARTER-R1.md", "docs/RESEARCH-ROADMAP-R1.md",
    "docs/PROJECT-CONTINUITY-PROTOCOL-R1.md",
    "docs/PROJECT-CONTINUITY-PROTOCOL-R2.md",
)

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def receipt(head):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "full commit required")
    require(git("rev-parse", head + "^{commit}").decode().strip() == head,
            "exact commit required")
    tree = {}
    for item in git("ls-tree", "-rz", head).split(b"\0"):
        if item:
            meta, path = item.split(b"\t", 1)
            mode, kind, sha = meta.decode().split()
            if kind == "blob":
                tree[path.decode("utf-8")] = sha
    def read(path):
        return json.loads(git("cat-file", "blob", tree[path]))
    state = read(STATE)
    if "next_history" in state:
        validate_history(state, lambda path: git("cat-file", "blob", tree[path]))
    paths = state["current_work_files"]
    require(isinstance(paths, list) and all(isinstance(p, str) for p in paths),
            "invalid work path list")
    require(len(paths) == len(set(paths)), "duplicate work paths")
    require(all(p in tree for p in paths), "missing work path")
    require(all(p in tree for p in BINDINGS), "missing authority binding")
    questions = read(QUESTIONS)["questions"]
    sources = read(SOURCES)["sources"]
    for rows in (questions, sources):
        ids = [x["id"] for x in rows]
        require(len(ids) == len(set(ids)), "duplicate ledger identity")
    require(all(isinstance(q["status"], str) and isinstance(q["priority"], str)
                for q in questions), "invalid question metadata")
    p0 = [q["id"] for q in questions if q["priority"] == "P0" and q["status"] == "open"]
    next_text = state["next"]
    require(isinstance(next_text, str) and bool(next_text.strip()), "empty NEXT")
    batch = state["last_batch"]["id"]
    require(isinstance(batch, str) and bool(batch), "missing batch ID")
    matching = [p for p in paths if p.startswith("docs/batches/" + batch + "-")]
    require(bool(matching), "missing active batch path")
    result = {
        "schema": "MH-R3-EXACT-HEAD-RECEIPT-V1",
        "head": head, "tree": git("rev-parse", head + "^{tree}").decode().strip(),
        "bindings": {p: tree[p] for p in BINDINGS},
        "paths_count": len(paths), "source_count": len(sources),
        "questions_count": len(questions),
        "open_count": sum(q["status"] == "open" for q in questions),
        "p0_open": p0, "last_batch": batch, "batch_paths": matching,
        "next_sha256": digest(next_text), "next_codepoints": len(next_text),
        "next_utf8_bytes": len(next_text.encode("utf-8")),
        "next_preview": next_text[:180], "result": "PASS",
        "scope": "PATH_IDENTITY_LEDGER_COUNTS_AND_NEXT_DIGEST_ONLY",
    }
    return encode_receipt(result)

def encode_receipt(result):
    encoded = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    require(len((encoded + "\n").encode("utf-8")) <= 4096,
            "receipt exceeds byte budget including newline")
    return encoded

def verify_byte_budget():
    # JSON object {"x":""} has eight UTF-8 bytes before adding a payload.
    for target in (4095, 4096, 4097, 4098):
        payload = {"x": "a" * (target - 9)}
        require(len((json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")) == target,
                "invalid ASCII test fixture")
        if target <= 4096:
            require(len((encode_receipt(payload) + "\n").encode("utf-8")) == target,
                    "valid ASCII line rejected")
        else:
            try:
                encode_receipt(payload)
            except ValueError as exc:
                require(str(exc) == "receipt exceeds byte budget including newline", "wrong failure reason")
            else:
                raise AssertionError("oversized ASCII line accepted")
    for extra in (0, 1):
        payload = {"x": "梅" * 1362 + "a" * (1 + extra)}
        target = 4096 + extra
        require(len((json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")) == target,
                "invalid multibyte test fixture")
        if not extra:
            require(len((encode_receipt(payload) + "\n").encode("utf-8")) == target,
                    "valid multibyte line rejected")
        else:
            try:
                encode_receipt(payload)
            except ValueError as exc:
                require(str(exc) == "receipt exceeds byte budget including newline", "wrong failure reason")
            else:
                raise AssertionError("oversized multibyte line accepted")
    print("RECEIPT_BYTE_BUDGET_PASS cases=6 includes_newline=true")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--head")
    group.add_argument("--verify-byte-budget", action="store_true")
    args = parser.parse_args()
    if args.verify_byte_budget:
        verify_byte_budget()
    else:
        print(receipt(args.head))
