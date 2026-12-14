"""Read-only exact-head ledger selection with reversible, byte-bounded pages."""
import argparse
import hashlib
import json
import re
import subprocess

LIMIT = 4096
FILES = {
    "state": ("docs/PROJECT-CURRENT-STATE-R1.json", None),
    "source": ("docs/SOURCE-REGISTRY-R1.json", "sources"),
    "question": ("docs/OPEN-QUESTIONS-R1.json", "questions"),
    "case": ("docs/CASE-REGISTRY-R1.json", "cases"),
}

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def exact_head(head):
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "full head required")
    require(git("rev-parse", head + "^{commit}").decode().strip() == head, "not exact commit")

def load(head, kind):
    path, key = FILES[kind]
    blob = git("rev-parse", head + ":" + path).decode().strip()
    doc = json.loads(git("cat-file", "blob", blob))
    if key is None:
        require(isinstance(doc, dict), "state must be object")
        return blob, doc
    return blob, index_rows(doc[key])

def index_rows(rows):
    require(isinstance(rows, list), "ledger must be list")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("id"), str)
                and bool(row["id"]), "invalid row identity")
        require(row["id"] not in result, "duplicate ledger id")
        result[row["id"]] = row
    return result

def select(kind, data, ident=None, field=None, fields=False):
    if kind == "state":
        require(ident is None, "state does not accept id")
        row = data
    else:
        require(ident is not None and ident in data, "unknown or missing id")
        row = data[ident]
    require(not (fields and field is not None), "choose field or inventory")
    if fields:
        return list(row.keys())
    if field is not None:
        require(field in row, "unknown field")
        return row[field]
    return row

def make_page(head, kind, blob, ident, field, fields, payload, digest, offset):
    require(type(offset) is int and 0 <= offset < len(payload), "invalid offset")
    def packet(end):
        return {
            "schema": "MH-R3-QUERY-PAGE-V1", "head": head, "kind": kind,
            "blob": blob, "id": ident, "field": field, "fields": fields,
            "encoding": "compact-json-codepoints", "payload_sha256": digest,
            "total_codepoints": len(payload), "offset": offset, "end": end,
            "next_offset": end if end < len(payload) else None,
            "chunk": payload[offset:end],
        }
    # At least one code point must fit. Check serialized envelope, not just raw chunk.
    lo, hi = offset + 1, min(len(payload), offset + LIMIT)
    require(len(encode(packet(lo)).encode("utf-8")) + 1 <= LIMIT,
            "metadata or first codepoint exceeds budget")
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if len(encode(packet(mid)).encode("utf-8")) + 1 <= LIMIT:
            lo = mid
        else:
            hi = mid - 1
    result = packet(lo)
    require(len(encode(result).encode("utf-8")) + 1 <= LIMIT, "page exceeds budget")
    return result

def verify_roundtrip(head, kind, blob, ident, field, fields, value):
    payload = encode(value)
    digest = sha(payload)
    offset, chunks, sizes = 0, [], []
    while offset is not None:
        page = make_page(head, kind, blob, ident, field, fields, payload, digest, offset)
        require(page["offset"] == offset and page["end"] > offset, "nonadvancing page")
        require(page["payload_sha256"] == digest, "digest mismatch")
        require(page["total_codepoints"] == len(payload), "length mismatch")
        chunks.append(page["chunk"])
        sizes.append(len(encode(page).encode("utf-8")) + 1)
        offset = page["next_offset"]
    rebuilt = "".join(chunks)
    require(rebuilt == payload and sha(rebuilt) == digest
            and json.loads(rebuilt) == value, "roundtrip mismatch")
    return len(sizes), max(sizes)

def reject(fn):
    try:
        fn()
    except (ValueError, TypeError):
        return
    raise AssertionError("negative test accepted")

def verify(head):
    # Actual records and state fields; output only aggregate receipt, not private/history text.
    total_pages, max_bytes, checked = 0, 0, 0
    counts, blobs = {}, {}
    for kind in FILES:
        blob, data = load(head, kind)
        blobs[kind] = blob
        items = [(None, k, v) for k, v in data.items()] if kind == "state" else [
            (k, None, v) for k, v in data.items()]
        counts[kind] = len(items)
        for ident, field, expected in items:
            value = select(kind, data, ident, field)
            require(value == expected, "selector changed value")
            n, maximum = verify_roundtrip(head, kind, blob, ident, field, False, value)
            total_pages += n
            max_bytes = max(max_bytes, maximum)
            checked += 1
    b = "0" * 40
    sample = {"id": "x", "note": '汉😀"\\\n\t' * 1200, "empty": "", "null": None}
    idx = index_rows([sample])
    checks = {}
    for label, value in [
        ("unicode_and_escaping", sample),
        ("empty_string", sample["empty"]),
        ("explicit_null", sample["null"]),
        ("field_inventory", select("source", idx, "x", fields=True)),
        ("nested", {"a": [False, 0, None, {"b": "字"}]}),
    ]:
        verify_roundtrip(head, "source", b, "x", None, False, value)
        checks[label] = True
    for label, fn in [
        ("duplicate_id", lambda: index_rows([sample, sample])),
        ("bad_id", lambda: index_rows([{"id": 3}])),
        ("unknown_id", lambda: select("source", idx, "no")),
        ("unknown_field", lambda: select("source", idx, "x", "no")),
        ("field_conflict", lambda: select("source", idx, "x", "note", True)),
        ("state_id", lambda: select("state", sample, "x")),
        ("negative_offset", lambda: make_page(head, "source", b, "x", None, False, "[]", sha("[]"), -1)),
        ("past_end", lambda: make_page(head, "source", b, "x", None, False, "[]", sha("[]"), 2)),
        ("oversized_metadata", lambda: make_page(head, "source", b, "x"*LIMIT, None, False, "[]", sha("[]"), 0)),
    ]:
        reject(fn)
        checks[label] = True
    return {"schema": "MH-R3-QUERY-VERIFY-V1", "head": head, "blobs": blobs,
            "counts": counts, "items_checked": checked, "pages_checked": total_pages,
            "max_page_bytes_including_newline": max_bytes,
            "synthetic_checks": checks, "result": "PASS",
            "scope": "LOSSLESS_VALUE_SELECTION_AND_PAGING_NOT_SEMANTIC_VALIDITY"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", required=True)
    parser.add_argument("--kind", choices=FILES)
    parser.add_argument("--id")
    parser.add_argument("--field")
    parser.add_argument("--fields", action="store_true")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    exact_head(args.head)
    if args.verify:
        require(args.kind is None and args.id is None and args.field is None
                and not args.fields and args.offset == 0, "verify takes only head")
        result = verify(args.head)
    else:
        require(args.kind is not None, "kind required")
        blob, data = load(args.head, args.kind)
        value = select(args.kind, data, args.id, args.field, args.fields)
        payload = encode(value)
        result = make_page(args.head, args.kind, blob, args.id, args.field,
                           args.fields, payload, sha(payload), args.offset)
    out = encode(result)
    require(len(out.encode("utf-8")) + 1 <= LIMIT, "output exceeds budget")
    print(out)
