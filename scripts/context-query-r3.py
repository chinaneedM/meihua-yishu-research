"""Read-only exact-head, exact-field queries with bounded UTF-8 output."""
import argparse
import hashlib
import json
import re
import subprocess
import sys

LIMIT = 4096
REQUEST_LIMIT = 8192
MAX_REQUEST_PAGES = 2
PAGE_SCHEMA = "MH-R3-QUERY-PAGE-V2"
FILES = {
    "state": ("docs/PROJECT-CURRENT-STATE-R1.json", None),
    "source": ("docs/SOURCE-REGISTRY-R1.json", "sources"),
    "question": ("docs/OPEN-QUESTIONS-R1.json", "questions"),
    "case": ("docs/CASE-REGISTRY-R1.json", "cases"),
}
# Deliberately fixed: never derive a model-facing field inventory from a record.
# Only scalar metadata is projected; other values require one exact --field.
SAFE_FIELDS = {
    "source": ("id", "title", "kind", "date"),
    "question": ("id", "topic", "question", "status", "priority"),
    "case": ("id", "title", "source_id"),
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
    require(kind in FILES, "unknown kind")
    require(not fields, "field inventory disabled; use one exact --field NAME")
    if kind == "state":
        require(ident is None, "state does not accept id")
        require(field is not None, "state requires one exact --field NAME")
        row = data
    else:
        require(isinstance(ident, str) and bool(ident) and ident in data,
                "unknown or missing exact id")
        row = data[ident]
        require(isinstance(row, dict) and row.get("id") == ident, "row identity mismatch")
    require(isinstance(row, dict), "record must be object")
    if field is not None:
        require(isinstance(field, str) and bool(field) and field in row, "unknown field")
        return row[field]
    result = {}
    for name in SAFE_FIELDS[kind]:
        if name in row:
            require(row[name] is None or type(row[name]) in (str, int, float, bool),
                    "default metadata must be scalar; use one exact --field NAME")
            result[name] = row[name]
    return result

def make_page(head, kind, blob, ident, field, fields, payload, digest, offset,
              selection=None):
    require(not fields, "field inventory disabled; use one exact --field NAME")
    require(type(offset) is int and 0 <= offset < len(payload), "invalid offset")
    if selection is None:
        selection = "EXACT_FIELD" if field is not None else "SAFE_FIELDS_V1"
    def packet(end):
        return {
            "schema": PAGE_SCHEMA, "head": head, "kind": kind,
            "blob": blob, "id": ident, "field": field, "fields": fields,
            "selection": selection,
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

def serialize_response(results, output_budget=LIMIT):
    """Build the complete wire response before writing even its first page."""
    require(type(output_budget) is int and 0 < output_budget <= REQUEST_LIMIT,
            "output budget must be between 1 and 8192 UTF-8 bytes")
    require(bool(results), "empty response")
    lines = [(encode(result) + "\n").encode("utf-8") for result in results]
    require(all(len(line) <= LIMIT for line in lines), "page exceeds byte budget")
    wire = b"".join(lines)
    require(len(wire) <= output_budget, "request exceeds total byte budget; request fewer pages")
    return wire

def render_query(head, kind, blob, data, ident=None, field=None, fields=False,
                 offset=None, pages=None, output_budget=LIMIT):
    require(offset is None or pages is None, "choose offset or exact page indexes")
    value = select(kind, data, ident, field, fields)
    payload = encode(value)
    digest = sha(payload)
    if offset is not None:
        selected = [make_page(head, kind, blob, ident, field, False,
                              payload, digest, offset)]
    else:
        wanted = [0] if pages is None else pages
        require(isinstance(wanted, (list, tuple))
                and 1 <= len(wanted) <= MAX_REQUEST_PAGES
                and all(type(i) is int and i >= 0 for i in wanted),
                "request one or two exact nonnegative page indexes")
        require(list(wanted) == sorted(set(wanted)),
                "page indexes must be unique and increasing")
        selected, position, page_index = [], 0, 0
        while page_index <= wanted[-1]:
            require(position is not None, "invalid page index")
            page = make_page(head, kind, blob, ident, field, False,
                             payload, digest, position)
            if page_index in wanted:
                selected.append(page)
            position = page["next_offset"]
            page_index += 1
    return serialize_response(selected, output_budget)

def verify_roundtrip(head, kind, blob, ident, field, fields, value):
    payload = encode(value)
    digest = sha(payload)
    offset, chunks, sizes = 0, [], []
    while offset is not None:
        page = make_page(head, kind, blob, ident, field, fields, payload, digest, offset,
                         selection="VALIDATION_INTERNAL")
        require(all(page[key] == expected for key, expected in {
            "schema": PAGE_SCHEMA, "head": head, "kind": kind, "blob": blob,
            "id": ident, "field": field, "fields": fields,
            "selection": "VALIDATION_INTERNAL",
        }.items()), "page binding mismatch")
        require(page["offset"] == offset and page["end"] > offset
                and page["end"] == offset + len(page["chunk"]), "nonadvancing page")
        require(page["chunk"] == payload[offset:page["end"]], "chunk mismatch")
        require(page["next_offset"] == (page["end"] if page["end"] < len(payload) else None),
                "next offset mismatch")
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
            # Full records are validated only in memory, never through the CLI projection.
            if kind == "state":
                require(select(kind, data, ident, field) == expected, "selector changed value")
            else:
                projected = select(kind, data, ident)
                require(set(projected) <= set(SAFE_FIELDS[kind]), "unsafe default projection")
            n, maximum = verify_roundtrip(head, kind, blob, ident, field, False, expected)
            total_pages += n
            max_bytes = max(max_bytes, maximum)
            checked += 1
    b = "0" * 40
    sample = {"id": "x", "title": "fixture", "kind": "test",
              "progress_B001": '汉😀"\\\n\t' * 1200, "empty": "", "null": None}
    idx = index_rows([sample])
    checks = {}
    for label, value in [
        ("unicode_and_escaping", sample),
        ("empty_string", sample["empty"]),
        ("explicit_null", sample["null"]),
        ("safe_projection", select("source", idx, "x")),
        ("explicit_history", select("source", idx, "x", "progress_B001")),
        ("nested", {"a": [False, 0, None, {"b": "字"}]}),
    ]:
        verify_roundtrip(head, "source", b, "x", None, False, value)
        checks[label] = True
    for label, fn in [
        ("duplicate_id", lambda: index_rows([sample, sample])),
        ("bad_id", lambda: index_rows([{"id": 3}])),
        ("missing_id", lambda: select("source", idx)),
        ("unknown_id", lambda: select("source", idx, "no")),
        ("unknown_field", lambda: select("source", idx, "x", "no")),
        ("field_inventory", lambda: select("source", idx, "x", fields=True)),
        ("field_conflict", lambda: select("source", idx, "x", "title", True)),
        ("whole_state", lambda: select("state", sample)),
        ("state_id", lambda: select("state", sample, "x")),
        ("negative_offset", lambda: make_page(head, "source", b, "x", None, False, "[]", sha("[]"), -1)),
        ("past_end", lambda: make_page(head, "source", b, "x", None, False, "[]", sha("[]"), 2)),
        ("oversized_metadata", lambda: make_page(head, "source", b, "x"*LIMIT, None, False, "[]", sha("[]"), 0)),
        ("total_budget", lambda: render_query(head, "source", b, idx, "x", "progress_B001", pages=[0, 1])),
    ]:
        reject(fn)
        checks[label] = True
    return {"schema": "MH-R3-QUERY-VERIFY-V1", "head": head, "blobs": blobs,
            "counts": counts, "items_checked": checked, "pages_checked": total_pages,
            "max_page_bytes_including_newline": max_bytes,
            "synthetic_checks": checks, "result": "PASS",
            "scope": "LOSSLESS_VALUE_SELECTION_AND_PAGING_NOT_SEMANTIC_VALIDITY"}

def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Migration from unrestricted R3 queries:
  state requires --field NAME; --fields inventories are disabled.
  source/question/case require one exact --id; defaults contain only:
    source: id,title,kind,date
    question: id,topic,question,status,priority
    case: id,title,source_id
  Other content, including progress_B... history, requires --field EXACT_NAME.
  One page is returned by default. --offset keeps codepoint-offset compatibility.
  --page INDEX or --pages I J selects at most two exact pages, starting at zero.
  Every JSONL page is <=4096 UTF-8 bytes, including its newline. The complete
  request defaults to 4096 bytes; --output-budget permits at most 8192 bytes.
  Pages are serialized and budgeted together before any stdout is written.
  Preserve head/blob/id/field/selection/digest and contiguous offsets when
  reconstructing a value. --validate (alias --verify) checks all records and
  pages in memory and emits only one summary. These budgets do not measure
  model context capacity or prove that historical obligations were reviewed.
""")
    parser.add_argument("--head", required=True)
    parser.add_argument("--kind", choices=FILES)
    parser.add_argument("--id", help="one exact ledger identity; no wildcard selection")
    parser.add_argument("--field", help="one exact field, including an explicitly needed history field")
    parser.add_argument("--fields", action="store_true", help="disabled legacy field inventory")
    position = parser.add_mutually_exclusive_group()
    position.add_argument("--offset", type=int, help="exact codepoint offset (legacy, defaults to 0)")
    position.add_argument("--page", type=int, help="one exact zero-based page index")
    position.add_argument("--pages", type=int, nargs="+", help="one or two increasing exact page indexes")
    parser.add_argument("--output-budget", type=int, help="total response UTF-8 bytes; default 4096, maximum 8192")
    parser.add_argument("--validate", "--verify", dest="validate", action="store_true",
                        help="validate all data in memory and output only a summary")
    args = parser.parse_args(argv)
    try:
        require(not args.fields, "field inventory disabled; use one exact --field NAME")
        exact_head(args.head)
        if args.validate:
            require(args.kind is None and args.id is None and args.field is None
                    and args.offset is None and args.page is None and args.pages is None
                    and args.output_budget is None, "validate/verify takes only head")
            wire = serialize_response([verify(args.head)])
        else:
            require(args.kind is not None, "kind required")
            blob, data = load(args.head, args.kind)
            pages = [args.page] if args.page is not None else args.pages
            wire = render_query(args.head, args.kind, blob, data, args.id, args.field,
                                offset=args.offset, pages=pages,
                                output_budget=LIMIT if args.output_budget is None else args.output_budget)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write(wire)

if __name__ == "__main__":
    main()
