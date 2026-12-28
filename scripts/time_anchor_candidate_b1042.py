"""B1042 research-only validator for complete, decoded B1034 records.

No migration, clock conversion, prediction, or writes. Requires jsonschema 4.26.0.
The optional sequence index is independent evidence, outside the frozen payload.
"""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / "docs/PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json").read_bytes())
FRAGMENT = json.loads((ROOT / "docs/PROSPECTIVE-TIME-ANCHOR-CANDIDATE-B1042.json").read_bytes())
EXTRA_TYPES = frozenset(FRAGMENT["$defs"]["addedAnchorType"]["enum"])
ANCHOR_FIELDS = FRAGMENT["$defs"]["anchorExtension"]["properties"]
ROLE_BASIS = "response_horizon_basis"
ORDERED_RULES = {"first_heard", "last_heard", "explicitly_selected", "single_item"}


def build_schema():
    """Open only named extension slots within the closed B1034 definitions."""
    Draft202012Validator.check_schema(FRAGMENT)
    schema = deepcopy(BASE)
    schema["$id"] = "urn:meihua:prospective:time-anchor-composed:b1042"
    defs = schema["$defs"]
    if defs.keys() & FRAGMENT["$defs"].keys():
        raise ValueError("candidate definition would overwrite a base definition")
    defs.update(deepcopy(FRAGMENT["$defs"]))
    casting_fields = FRAGMENT["properties"]["casting_input"]["properties"]
    for name, fields in (("castingInput", casting_fields), ("timeAnchor", ANCHOR_FIELDS)):
        target = defs[name]["properties"]
        if defs[name]["additionalProperties"] is not False or fields.keys() & target.keys():
            raise ValueError("B1034 extension point changed: " + name)
        # The fragment in allOf below carries all constraints for these slots.
        target.update(dict.fromkeys(fields, True))
    defs["timeAnchor"]["properties"]["anchor_type"]["enum"].extend(sorted(EXTRA_TYPES))
    schema.setdefault("allOf", []).append({"properties": deepcopy(FRAGMENT["properties"])})
    Draft202012Validator.check_schema(schema)
    return schema


def _load_business_rules():
    # Isolate constants in a fresh module. In particular, never strip fields or
    # recompute the supplied hash before the original freeze check runs.
    path = ROOT / "scripts/audit-learning-name-endpoints-b1034.py"
    spec = importlib.util.spec_from_file_location("b1042_isolated_b1034", path)
    rules = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rules)
    rules.ANCHOR_ALLOWED_FIELDS = rules.ANCHOR_ALLOWED_FIELDS.union(ANCHOR_FIELDS)
    rules.ANCHOR_TYPES = rules.ANCHOR_TYPES.union(EXTRA_TYPES)
    return rules


# Deterministic project subset for full timestamps. jsonschema's optional
# date-time dependency is not present in every environment. Partial local
# anchor strings have no format annotation and retain B1038's rules.
FORMATS = FormatChecker(formats=[])


@FORMATS.checks("date-time", raises=ValueError)
def _full_timestamp(value):
    if not isinstance(value, str):
        return True  # type is checked separately
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}"
                        r"(?:[.][0-9]+)?(?:[Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value):
        return False
    return datetime.fromisoformat(value.upper().replace("Z", "+00:00")).tzinfo is not None


STRUCTURE = Draft202012Validator(build_schema(), format_checker=FORMATS)
_RULES = _load_business_rules()


def _selection_check(selection, sequences, errors, review):
    if not selection:
        return
    if selection["selection_rule"] not in ORDERED_RULES:
        review.append("observation_rule_unknown")
    ref = selection["sequence_ref"]
    item = selection["selected_item_ref"]
    rule = selection["selection_rule"]
    if ref is None or sequences is None:
        review.append("observation_order_unverified")
        return
    if not isinstance(sequences, dict) or ref not in sequences:
        errors.append("observation_sequence_not_found")
        return
    items = sequences[ref]
    if (not isinstance(items, list) or not items
            or any(not isinstance(s, str) or not s.strip() for s in items)
            or len(set(items)) != len(items)):
        errors.append("invalid_observation_sequence")
        return
    if rule == "single_item" and len(items) != 1:
        errors.append("observation_not_single_item")
    if item is not None and item not in items:
        errors.append("selected_observation_not_in_sequence")
    elif ((rule == "first_heard" and item != items[0])
          or (rule == "last_heard" and item != items[-1])):
        errors.append("observation_order_mismatch")


def inspect_record(record, *, sequences=None):
    """Return error codes and non-blocking evidence flags without exposing raw inputs."""
    errors, review = [], []
    for violation in STRUCTURE.iter_errors(record):
        location = "/".join(str(key) for key in violation.absolute_path)
        errors.append(f"schema:/{location}:{violation.validator}")
    if errors:
        return errors, review
    try:
        errors.extend(_RULES.validate_record(record))
    except OverflowError:
        errors.append("time_out_of_representable_range")
    except UnicodeError:
        errors.append("invalid_text_encoding")
    except OSError:
        errors.append("timezone_data_unreadable")

    casting = record["casting_input"]
    _selection_check(casting.get("observation_selection"), sequences, errors, review)
    endpoints = Counter(ep["endpoint_id"] for ep in record["prediction"]["endpoints"])
    bases = set()
    selected = set(casting.get("selected_time_anchor_ids", []))
    for a in record.get("time_anchors", []):
        kind, aid = a["anchor_type"], a["anchor_id"]
        if kind in {"house_construction_start", "target_event"}:
            review.append(f"legacy_anchor:{aid}:{kind}")
        if a["precision"] in {"relative_horizon", "season_and_hour"}:
            review.append(f"legacy_precision:{aid}:{a['precision']}")
        if kind in EXTRA_TYPES:
            review.append(f"verify_source:{aid}:{kind}")
        uses_basis = False
        for role in a.get("time_use_roles", []):
            if role["role"] != ROLE_BASIS:
                continue
            uses_basis = True
            endpoint = role["endpoint_id"]
            if endpoints[endpoint] == 0:
                errors.append("basis_endpoint_not_found")
            elif endpoints[endpoint] > 1:
                errors.append("basis_endpoint_ambiguous")
            if endpoint in bases:
                errors.append("multiple_bases_for_endpoint")
            bases.add(endpoint)
            if kind in _RULES.NON_INPUT_ANCHOR_TYPES:
                errors.append("nonprospective_horizon_basis")
        if a.get("time_expression_form") == "sequence_position" and (aid in selected or uses_basis):
            errors.append("sequence_position_is_not_time")
        if kind == "target_event" and "time_expression_form" in a:
            errors.append("forecast_belongs_to_endpoint")
        if kind == "event_occurrence" and a["reference_role"] == "target" and (aid in selected or uses_basis):
            # A pre-existing trigger and a later outcome may share this label.
            review.append(f"verify_known_before_freeze:{aid}")
    return errors, review


def validate_record(record, *, sequences=None):
    """List errors only. Use inspect_record to keep unresolved evidence flags."""
    return inspect_record(record, sequences=sequences)[0]


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def _reject_constant(_):
    raise ValueError("non-JSON number")


def _read(path):
    raw = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()
    value = json.loads(raw, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    # Reject unpaired surrogates and out-of-range numbers before any freeze check.
    json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("record", nargs="?", help="synthetic JSON record or - for stdin")
    parser.add_argument("--sequences", help="optional local JSON map of sequence IDs to ordered item IDs")
    mode.add_argument("--print-schema", action="store_true", help="emit composed research schema")
    args = parser.parse_args()
    if args.print_schema:
        print(json.dumps(STRUCTURE.schema, ensure_ascii=False, indent=2))
        return 0
    try:
        record = _read(args.record)
        index = _read(args.sequences) if args.sequences else None
        if args.sequences and not isinstance(index, dict):
            raise ValueError("not an index")
        errors, review = inspect_record(record, sequences=index)
    except (OSError, ValueError, RecursionError):
        errors, review = ["unreadable_or_invalid_json"], []
    print(json.dumps({"status": "FAIL" if errors else "PASS", "errors": errors, "review": review}))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
