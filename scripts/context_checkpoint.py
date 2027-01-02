"""Bounded locator for a saved, unfinished package. Not a completed research audit."""
import json
import re

POINTER = "docs/CURRENT-WORK-PACKAGE-CHECKPOINT-R1.json"
LIMIT = 1024
FIELDS = {"schema", "status", "last_completed_batch", "package", "note_path", "note_blob"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "duplicate checkpoint key")
        out[k] = v
    return out


def tree_blob(git, head, path):
    """Exact tree lookup. Only a missing path returns None; errors propagate."""
    raw = git("ls-tree", "-z", head, "--", path)
    if not raw:
        return None
    records = raw.split(b"\0")
    require(len(records) == 2 and records[-1] == b"", "checkpoint tree entry ambiguous")
    entry, sep, name = records[0].partition(b"\t")
    fields = entry.split()
    require(sep and name == path.encode("utf-8") and len(fields) == 3
            and fields[:2] == [b"100644", b"blob"], "checkpoint must be regular tracked file")
    sha = fields[2].decode("ascii")
    require(re.fullmatch(r"[0-9a-f]{40}", sha) is not None, "invalid checkpoint blob")
    return sha


def load_checkpoint(last_batch, current_task, read, lookup):
    pointer_blob = lookup(POINTER)
    if pointer_blob is None:
        return None
    raw = read(POINTER)
    require(len(raw) <= LIMIT, "checkpoint pointer exceeds byte budget")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
    require(isinstance(obj, dict) and set(obj) == FIELDS, "checkpoint fields mismatch")
    require(all(isinstance(v, str) for v in obj.values()), "checkpoint values must be strings")
    require(obj["schema"] == "MH-WORK-PACKAGE-CHECKPOINT-V1"
            and obj["status"] == "PARTIAL", "checkpoint is not a partial locator")
    require(obj["last_completed_batch"] == last_batch, "checkpoint completion anchor stale")
    targets = re.findall(r"(?<![A-Za-z0-9])(B[1-9][0-9]*)(?![0-9])", current_task)
    require(len(targets) == 1 and obj["package"] == targets[0], "checkpoint target mismatch")
    require(re.fullmatch(r"B[1-9][0-9]*", last_batch) is not None
            and int(obj["package"][1:]) > int(last_batch[1:]), "checkpoint must remain unfinished")
    path = obj["note_path"]
    require(re.fullmatch(r"docs/research/" + obj["package"] + r"-[A-Za-z0-9_-]+\.md", path)
            is not None and len(path) <= 180, "invalid checkpoint note path")
    sha = obj["note_blob"]
    require(re.fullmatch(r"[0-9a-f]{40}", sha) is not None
            and lookup(path) == sha, "missing or changed checkpoint note")
    return {"package": obj["package"], "status": "PARTIAL", "path": path,
            "note_blob": sha, "pointer_blob": pointer_blob}


def guard_transition(old, new, old_batch, new_batch, lookup_after):
    if old is None:
        return
    require(lookup_after(old["path"]) == old["note_blob"], "prior checkpoint note altered")
    if old_batch == new_batch:
        require(new is not None and new["package"] == old["package"],
                "unfinished checkpoint silently dropped")
