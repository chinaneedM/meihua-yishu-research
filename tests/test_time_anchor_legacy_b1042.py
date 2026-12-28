"""Replay actual B1034/B1035/B1038 validator inputs without migrating records."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

from time_anchor_candidate_b1042 import validate_record


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "docs/PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json"
TEMPLATE = ROOT / "docs/PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json"
SUITES = (
    ("audit-learning-name-endpoints-b1034", 35),
    ("audit-prospective-record-boundaries-b1035", 31),
    ("audit-prospective-time-anchors-b1038", 46),
)


def replay(script, cases):
    """Instrument only a fresh module. Keep all nested checks, deduplicate later."""
    spec = importlib.util.spec_from_file_location(script, ROOT / "scripts" / (script + ".py"))
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    legacy = getattr(suite, "b1034", suite)
    original = legacy.validate_record

    def collect(record):
        # Snapshot at call time. A single record_id can have many test mutations.
        key = json.dumps(record, ensure_ascii=False, sort_keys=True)
        errors = original(record)
        cases.setdefault(key, set()).add(not errors)
        return errors

    with patch.object(legacy, "validate_record", collect):
        if script.endswith("b1034"):
            return suite.self_test(json.loads(SCHEMA.read_bytes()), json.loads(TEMPLATE.read_bytes()))
        if script.endswith("b1035"):
            return suite.self_test()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            suite.main()
        return json.loads(output.getvalue())


class LegacyCompatibility(unittest.TestCase):
    def test_unchanged_legacy_contract_and_records(self):
        # Byte identities at the B1041 baseline, independent of the candidate.
        pinned = {
            SCHEMA: "54ee9448d163e5bdaaff8d9862ddd90ee66b87d6774467b72b4a9c0588302b9a",
            TEMPLATE: "76eb9da269b6ae7fc713a50f43704f2097ebb63a1c270eb5e82b7cb19738fcc7",
        }
        cases = {}
        for script, expected in SUITES:
            result = replay(script, cases)
            self.assertEqual((result["status"], result["passed"], result["total"]),
                             ("PASS", expected, expected), script)

        schema = json.loads(SCHEMA.read_bytes())
        Draft202012Validator.check_schema(schema)
        # No optional format assertions. Civil dates and zones still use B1034 checks.
        validator = Draft202012Validator(schema)
        counts = {(True, True): 0, (True, False): 0, (False, True): 0, (False, False): 0}
        for index, (snapshot, verdicts) in enumerate(cases.items()):
            self.assertEqual(len(verdicts), 1, "legacy validations disagree on the same input")
            accepted = next(iter(verdicts))
            record = json.loads(snapshot)
            counts[accepted, validator.is_valid(record)] += 1
            with self.subTest(case=index, record_id=record["record_id"]):
                errors = validate_record(record)
                self.assertIsInstance(errors, list)
                self.assertEqual(not errors, accepted, errors)
                self.assertEqual(json.dumps(record, ensure_ascii=False, sort_keys=True), snapshot)
        # A structural pass alone would incorrectly admit 42 negative records.
        self.assertEqual(counts, {(True, True): 28, (True, False): 0,
                                  (False, True): 42, (False, False): 8})
        for path, expected in pinned.items():
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, path.name)
