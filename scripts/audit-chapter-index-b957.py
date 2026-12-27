"""Verify the three-witness text index without reclassifying doubtful glyphs."""
import copy
import hashlib
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
BOOKS = ("ndl", "kyushu", "keio")
NAMES = ("国会", "九州", "庆应")


def audit_path(number):
    path, = DOCS.glob(f"*-B{number}.json")
    return path


def load(number):
    return json.loads(audit_path(number).read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_positions(docs, entries):
    """Cross-check earlier heading coordinates against body lengths."""
    result = {}
    sequence = docs[941]["literal_heading_occurrence_sequences"]
    for book in BOOKS:
        width = 10 if book == "keio" else 12

        def address(page, side, col):
            assert side in ("L", "R") and 1 <= col <= width
            return (2 * page + int(side == "L")) * width + col - 1

        def locus(offset):
            half, col = divmod(offset, width)
            return f"{half // 2}{'RL'[half % 2]}{col + 1}"

        if book == "keio":
            heads = []
            for j, row in enumerate(docs[939]["witnesses"]["keio"]["headings"]):
                z = row["location"]
                title = row["heading_reading"]
                if j == 6:
                    assert title == "飲食占第七"
                    title = "飲食第七"
                heads.append((address(z["physical_pdf_page"], z["image_side"],
                                      z["main_column_from_right"]), title))
            closing = address(36, "R", 6)
            blanks = set()
        else:
            heads = []
            for row in sequence["ndl" if book == "ndl" else "kyushu_B938"]:
                z = row["heading_location"]
                heads.append((address(z["canvas"], z["side"][0].upper(),
                                      z["column_from_right"]), row["heading_raw"]))
            closing = address(45, "R", 4)
            blanks = {address(40, "R", c) for c in range(8, 12)}
            if book == "ndl":
                blanks.add(address(39, "R", 12))
        filled = {i for i, _ in heads}
        assert len(filled) == len(heads) and not filled.intersection(blanks)
        start = heads[0][0]
        main = list(heads)
        if book == "kyushu":
            assert main.pop(4) == (address(39, "R", 12), "生產占第五")
        assert len(main) == 18
        for pos, (i, title) in enumerate(main, 1):
            row = entries[pos, book]
            assert title == row["heading"]
            body = set(range(i + 1, i + 1 + row["columns"]))
            assert not body.intersection(filled | blanks)
            row.update(heading_at=locus(i), first_at=locus(min(body)), last_at=locus(max(body)))
            filled.update(body)
        assert filled | blanks == set(range(start, closing))
        result[book] = {"width": width, "start": locus(start), "end": locus(closing - 1),
                        "slots": closing - start, "heading_occurrences": len(heads),
                        "blank_slots": [locus(i) for i in sorted(blanks)]}
    return result


def index(chapters):
    entries = {}
    docs = {i: load(i) for i in [939, 941, *range(945, 954), 955, 956]}
    titles = {b: docs[953]["witnesses"][b]["inherited_title_sequence"].copy()
              for b in BOOKS}
    assert titles["kyushu"][4] == titles["kyushu"][6] == "生產占第五"
    del titles["kyushu"][4]  # Only the later occurrence opens the body.
    assert titles["kyushu"] == titles["ndl"]
    original = chapters["food"]["庆应"]["columns_including_title"]["32右·2"]
    assert original == "飲食才七" and titles["keio"][6] == "飲食占第七"
    titles["keio"][6] = original.replace("才", "第")

    def add(i, book, title, pointer, columns):
        assert columns and all(isinstance(x, str) and x.strip() for x in columns)
        position = titles[book].index(title) + 1
        assert (position, book) not in entries
        entries[position, book] = {
            "position": position, "book": book, "heading": title,
            "batch": f"B{i}", "path_in_audit": pointer, "columns": len(columns),
            "start": columns[0][:6], "end": columns[-1][-6:],
            "body_sha256": digest("\n".join(columns).encode("utf-8")),
        }

    for book in BOOKS:
        rows = docs[945]["column_readings"][book]
        if book == "keio":
            values = [x["diplomatic_reading"] for x in rows if x["role"].startswith("body")]
        else:
            values = [x["main_text_reading"] for x in rows]
        assert values[0].startswith("凡占行人" if book == "keio" else "凡占待人")
        add(945, book, titles[book][12], f"/column_readings/{book}", values)

    for batch in (946, 947, 948):
        for field in ("printed_witness_report", "keio_witness_report"):
            for j, section in enumerate(docs[batch][field]["passages"]):
                book = section.get("witness", "keio")
                title = section.get("heading") or section.get("title_reading") or section["title"]
                key = "reading"
                if batch == 948:
                    key = "reading_with_unresolved_tokens" if book == "keio" else "main_text"
                add(batch, book, title, f"/{field}/passages/{j}/columns",
                    [x[key] for x in section["columns"]])

    for j, row in enumerate(docs[949]["passages"]):
        add(949, row["witness"].lower(), row.get("title") or row["title_reading"],
            f"/passages/{j}/body_columns", [x["main_text"] for x in row["body_columns"]])

    for batch in (950, 951):
        for j, row in enumerate(docs[batch]["witness_sections"]):
            title = row["heading_reading"] if batch == 950 else row["heading"]["main_text"]
            add(batch, row["key"], title, f"/witness_sections/{j}/columns",
                [x["main_reading"] for x in row["columns"]])

    for j, (name, book) in enumerate(zip(NAMES, BOOKS)):
        rows = docs[952]["witnesses"][j]["columns"]
        assert docs[952]["witnesses"][j]["id"] == docs[953]["witnesses"][book]["source_id"]
        for label in ("官訟", "墳墓"):
            title, = [r["text"] for r in rows if r["kind"] == "heading" and
                      r["text"].startswith(label)]
            add(952, book, title, f"/witnesses/{j}/columns",
                [r["text"] for r in rows if r["kind"] == label])
        for batch, pointer, source in [
            (955, "/columns", docs[955]["columns"]),
            (956, "/chapters", docs[956]["chapters"]),
            (957, "/chapters/birth", chapters["birth"]),
            (957, "/chapters/food", chapters["food"]),
        ]:
            row = source[name]
            assert row["source"] == docs[953]["witnesses"][book]["source_id"]
            title, *values = row["columns_including_title"].values()
            assert len(values) == row["principal_columns"]
            add(batch, book, title.replace("才", "第").replace("産", "產"),
                f"{pointer}/{name}/columns_including_title", values)

    spans = check_positions(docs, entries)
    ordered = []
    for pos in range(1, 19):
        group = [entries[pos, b] for b in BOOKS]
        assert len({r["batch"] for r in group}) == 1
        assert group[0]["columns"] == group[1]["columns"]
        ordered.extend(group)
    assert len(ordered) == len(entries) == 54
    files = {f"B{i}": {"file": audit_path(i).name,
                       "sha256": digest(audit_path(i).read_bytes())} for i in docs}
    return {"prior_audits": files, "spans": spans, "rows": ordered,
            "principal_columns": {b: sum(x["columns"] for x in ordered if x["book"] == b)
                                  for b in BOOKS}}


def negative_controls(chapters, reference):
    results = {}
    for label in ("omit", "duplicate", "empty", "rewrite", "heading", "swap"):
        sample = copy.deepcopy(chapters)["food"]["庆应"]
        data = {**chapters, "food": {**chapters["food"], "庆应": sample}}
        cols = sample["columns_including_title"]
        if label == "omit":
            del cols["32右·5"]
            sample["principal_columns"] -= 1
        elif label == "duplicate":
            cols["32右·8"] = cols["32右·7"]
            sample["principal_columns"] += 1
        elif label == "empty":
            cols["32右·5"] = ""
        elif label == "rewrite":
            cols["32右·5"] = cols["32右·5"].replace("魚", "食")
        elif label == "heading":
            cols["32右·2"] = "飲食占第七"
        else:
            cols["32右·5"], cols["32右·6"] = cols["32右·6"], cols["32右·5"]
        try:
            trial = index(data)
        except (AssertionError, ValueError):
            assert label in ("omit", "duplicate", "empty", "heading")
            results[label] = "structural_rejection"
        else:
            assert label in ("rewrite", "swap") and trial != reference
            results[label] = "index_mismatch"
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    record = load(957)
    calculated = index(record["chapters"])
    assert calculated == record["index"]
    assert record["script_sha256"] == digest(Path(__file__).read_bytes())
    assert negative_controls(record["chapters"], calculated) == record["negative_controls"]
    print("54 indexed passages verified", calculated["principal_columns"])
