"""Lossless NEXT archive and append-only audit references (not semantic review)."""
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

STATE = "docs/PROJECT-CURRENT-STATE-R1.json"
FROZEN = {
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


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def audit_path(path):
    require(isinstance(path, str) and path.startswith("docs/")
            and path.endswith(".json") and not PurePosixPath(path).is_absolute()
            and ".." not in PurePosixPath(path).parts and ":" not in path
            and "\\" not in path, "invalid audit path")
    return path


def active_text(state, audit):
    require(audit.get("batch") == state["last_batch"]["id"], "active batch mismatch")
    values = (audit.get("summary"), audit.get("next"))
    require(all(isinstance(v, str) and v.strip() for v in values), "missing active text")
    return values[0] + " " + values[1]


def archive_and_chain(manifest, read_bytes):
    require(isinstance(manifest, dict), "invalid NEXT history manifest")
    require(set(manifest) == set(FROZEN) | {"audit_chain"}, "invalid manifest fields")
    require(all(manifest[k] == v and type(manifest[k]) is type(v)
                for k, v in FROZEN.items()), "frozen NEXT provenance changed")
    raw = read_bytes(FROZEN["path"])
    require(isinstance(raw, bytes), "archive reader must return bytes")
    text = raw.decode("utf-8")
    require(len(raw) == FROZEN["utf8_bytes"] and len(text) == FROZEN["codepoints"]
            and digest(raw) == FROZEN["sha256"], "frozen NEXT archive differs")
    chain = manifest["audit_chain"]
    require(isinstance(chain, list), "invalid audit chain")
    require(digest(read_bytes(BASE_AUDIT)) == BASE_AUDIT_SHA256, "baseline audit changed")
    seen_batches, seen_paths = {FROZEN["through_batch"]}, {BASE_AUDIT}
    previous_number = int(FROZEN["through_batch"][1:])
    for item in chain:
        require(isinstance(item, dict) and set(item) == {"batch", "audit", "active_sha256", "audit_sha256"},
                "invalid audit chain entry")
        batch, path = item["batch"], audit_path(item["audit"])
        require(isinstance(batch, str) and re.fullmatch(r"B[1-9][0-9]*", batch), "invalid chain batch")
        require(int(batch[1:]) > previous_number, "audit batches must increase after the archive")
        require(batch not in seen_batches and path not in seen_paths, "duplicate audit chain entry")
        audit_raw = read_bytes(path)
        require(digest(audit_raw) == item["audit_sha256"], "historical audit bytes changed")
        audit = json.loads(audit_raw)
        text_value = active_text({"last_batch": {"id": batch}}, audit)
        require(digest(text_value.encode("utf-8")) == item["active_sha256"],
                "historical audit text changed")
        seen_batches.add(batch)
        seen_paths.add(path)
        previous_number = int(batch[1:])
    return text, chain


def validate(state, read_bytes):
    # Presence is explicit: malformed/removed R5 metadata must not silently downgrade.
    require("next_history" in state, "R5 NEXT history manifest required")
    history, chain = archive_and_chain(state["next_history"], read_bytes)
    path = audit_path(state["last_batch"]["public_audit"])
    audit = json.loads(read_bytes(path))
    active = active_text(state, audit)
    require(state.get("next") == active, "current NEXT must equal latest audit summary plus task")
    expected = chain[-1] if chain else {"batch": FROZEN["through_batch"], "audit": BASE_AUDIT}
    require(expected["batch"] == state["last_batch"]["id"] and expected["audit"] == path,
            "latest audit missing from history chain")
    return {"archive": history, "chain": chain, "active": active, "audit": audit}


def check_transition(before, after, read_before, read_after, base_head):
    result = validate(after, read_after)
    if "next_history" in before:
        validate(before, read_before)
        old, new = before["next_history"]["audit_chain"], after["next_history"]["audit_chain"]
        changed = before["last_batch"]["id"] != after["last_batch"]["id"]
        require(new[:len(old)] == old and len(new) == len(old) + int(changed),
                "audit chain must append exactly one entry per new batch")
        require(read_before(FROZEN["path"]) == read_after(FROZEN["path"]),
                "immutable NEXT archive changed")
        for path in [BASE_AUDIT] + [item["audit"] for item in old]:
            require(read_before(path) == read_after(path), "prior audit bytes changed")
    else:
        require(base_head == FROZEN["source_head"], "migration must use pinned source HEAD")
        require(before["next"].encode("utf-8") == read_after(FROZEN["path"]),
                "migration is not byte-for-byte lossless")
        require(result["chain"] == [], "migration must not add a research batch")
        allowed = {"next", "next_history", "current_work_files"}
        require({k: v for k, v in before.items() if k not in allowed}
                == {k: v for k, v in after.items() if k not in allowed},
                "migration changed unrelated state")
        old_paths, new_paths = before["current_work_files"], after["current_work_files"]
        require(new_paths[:len(old_paths)] == old_paths and len(new_paths) == len(set(new_paths)),
                "migration removed/reordered existing work paths")
        for path in ("docs/SOURCE-REGISTRY-R1.json", "docs/OPEN-QUESTIONS-R1.json",
                     "docs/CASE-REGISTRY-R1.json", BASE_AUDIT):
            require(read_before(path) == read_after(path), "migration modified a research ledger")
    return result


def refresh(root):
    """After writing the new audit and last_batch, update NEXT and append one reference."""
    state_path = root / STATE
    state = json.loads(state_path.read_bytes())
    reader = lambda path: (root / path).read_bytes()
    _, chain = archive_and_chain(state.get("next_history"), reader)
    path = audit_path(state["last_batch"]["public_audit"])
    audit = json.loads(reader(path))
    active = active_text(state, audit)
    batch = state["last_batch"]["id"]
    latest = chain[-1] if chain else {"batch": FROZEN["through_batch"], "audit": BASE_AUDIT}
    if batch != latest["batch"]:
        require(isinstance(batch, str) and re.fullmatch(r"B[1-9][0-9]*", batch)
                and int(batch[1:]) > int(latest["batch"][1:]), "new batch must increase")
        require(batch not in {i["batch"] for i in chain} | {FROZEN["through_batch"]},
                "cannot reuse a historical batch")
        chain.append({"batch": batch, "audit": path,
                      "active_sha256": digest(active.encode("utf-8")),
                      "audit_sha256": digest(reader(path))})
    else:
        require(path == latest["audit"], "cannot replace the latest audit path")
    state["next"] = active
    validate(state, reader)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"result": "REFRESHED", "batch": batch, "next_utf8_bytes": len(active.encode("utf-8")),
            "post_archive_audits": len(chain)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", required=True)
    args = parser.parse_args()
    print(json.dumps(refresh(Path.cwd()), ensure_ascii=False, separators=(",", ":")))
