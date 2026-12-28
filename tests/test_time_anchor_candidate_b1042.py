"""B1042 synthetic counterexamples and inherited text-to-input projections."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator

import time_anchor_candidate_b1042 as candidate

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("b1038", ROOT / "scripts/audit-prospective-time-anchors-b1038.py")
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)
INDEX = {"talk": ["line1", "line2", "line3"]}
CONTEXT = {"role": "interpretive_calendar_context"}


def basis(endpoint):
    return {"role": "response_horizon_basis", "endpoint_id": endpoint}


def selection(rule="last_heard", item="line3", sequence="talk"):
    return {"selection_rule": rule, "selected_item_ref": item,
            "sequence_ref": sequence, "selection_basis": "source_rule"}


def new_anchor(kind="house_origin", **values):
    a = fixtures.anchor("a2", kind, "屋宅初创之时", "unknown", "object", source="synthetic:B1042")
    a.update(values)
    return a


def draft(*anchors, selected=()):
    return fixtures.synthetic_record("MH-OBS-B1042-DRAFT-0001", anchors=list(anchors), selected=selected)


def combined():
    """Synthetic pre-registration exercises the real hash path. No actual enrolment."""
    record = fixtures.registered_record()
    record["casting_input"].update(method="mixed", observation_selection=selection())
    anchors = record["time_anchors"]
    anchors[0].update(time_use_roles=[CONTEXT.copy(), basis("P1")], time_expression_form="absolute_calendar")
    anchors.append(new_anchor(house_origin_event_kind="unspecified_by_source", time_expression_form="unknown"))
    anchors.append(new_anchor(
        "last_observed", anchor_id="last", reference_role="observer", raw_time_text="2026-12-27T19:50",
        normalized_local_datetime="2026-12-27T19:50", precision="minute", calendar_basis="gregorian_civil",
        time_expression_form="absolute_calendar", time_use_roles=[basis("P2")], source_ref="synthetic:tree-view:2"))
    endpoints = record["prediction"]["endpoints"]
    other = deepcopy(endpoints[0])
    other.update(endpoint_id="P2", primary=False, definition="收到另一项书面通知")
    other["observation_window"]["target_event"] = "第二项通知"
    endpoints.append(other)
    record["freeze"]["payload_sha256"] = fixtures.b1034.freeze_digest(record)
    return record


class Candidate(unittest.TestCase):
    def check(self, record, failure=None, *, review=None, sequences=None):
        before = deepcopy(record)
        errors, flags = candidate.inspect_record(record, sequences=sequences)
        self.assertEqual(record, before)
        if failure == "schema":
            self.assertTrue(any(code.startswith("schema:") for code in errors), errors)
        elif failure:
            self.assertIn(failure, errors)
        else:
            self.assertEqual(errors, [])
        if review:
            self.assertIn(review, flags)
        return flags

    def test_isolated_schema_and_closed_objects(self):
        record = combined()
        self.check(record, sequences=INDEX)
        self.assertEqual(candidate.BASE, fixtures.SCHEMA)
        self.assertFalse(Draft202012Validator(fixtures.SCHEMA).is_valid(record))
        self.assertIn("invalid_time_anchor_type", fixtures.b1034.validate_record(record))
        self.assertEqual(candidate.STRUCTURE.schema, candidate.build_schema())
        for location in ("root", "casting", "selection", "anchor", "role"):
            with self.subTest(location=location):
                r = combined()
                layers = {"root": r, "casting": r["casting_input"],
                          "selection": r["casting_input"]["observation_selection"],
                          "anchor": r["time_anchors"][0], "role": r["time_anchors"][0]["time_use_roles"][0]}
                layers[location]["unregistered"] = True
                self.check(r, "schema")

    def test_same_time_different_sentence(self):
        first = draft(new_anchor("message_received", raw_time_text="同一录音接收时刻"))
        first["casting_input"]["observation_selection"] = selection("first_heard", "line1")
        last = deepcopy(first)
        last["casting_input"]["observation_selection"] = selection()
        for r in (first, last):
            self.check(r, sequences=INDEX)
            self.assertEqual(r["casting_input"]["selected_time_anchor_ids"], [])
        self.assertEqual(first["time_anchors"], last["time_anchors"])
        self.assertNotEqual(fixtures.b1034.freeze_digest(first), fixtures.b1034.freeze_digest(last))
        self.check(last, review="observation_order_unverified")
        self.check(last, "observation_order_mismatch", sequences={"talk": list(reversed(INDEX["talk"]))})

    def test_sequence_index_and_missing_evidence(self):
        r = deepcopy(fixtures.TEMPLATE)  # no time extension required
        cases = [
            (selection("first_heard", "line3"), INDEX, "observation_order_mismatch"),
            (selection("explicitly_selected", "line2"), INDEX, None),
            (selection("explicitly_selected", "a2"), INDEX, "selected_observation_not_in_sequence"),
            (selection(), {}, "observation_sequence_not_found"),
            (selection(), {"talk": ["line3", "line3"]}, "invalid_observation_sequence"),
            (selection(), {"talk": [" "]}, "invalid_observation_sequence"),
            (selection("single_item", None), INDEX, "observation_not_single_item"),
            (selection("single_item", None), {"talk": ["one"]}, None),
            (selection("unknown", None, None), None, None),
            (selection("unknown", "absent"), INDEX, "selected_observation_not_in_sequence"),
        ]
        for value, index, error in cases:
            with self.subTest(value=value, index=index):
                r["casting_input"]["observation_selection"] = value
                self.check(r, error, sequences=index)
        r["casting_input"]["observation_selection"] = selection(sequence=None)
        self.check(r, review="observation_order_unverified", sequences=INDEX)

    def test_invalid_selection(self):
        bad = [selection(rule, None) for rule in ("first_heard", "last_heard", "explicitly_selected")]
        bad += [selection(item=" \t"), selection(sequence=""), selection("last_observed"),
                dict(selection(), selection_basis="numeric_casting_input"), "last_heard", {}, None]
        for value in bad:
            with self.subTest(value=value):
                r = draft()
                r["casting_input"]["observation_selection"] = value
                self.check(r, "schema")

    def test_last_observed_needs_traceable_source(self):
        a = new_anchor("last_observed", raw_time_text="树木系列第二次观察", reference_role="observer")
        self.check(draft(a), review="verify_source:a2:last_observed")
        self.check(draft(dict(a, source_ref=None)), "schema")
        self.check(draft(dict(a, anchor_type="last_heard")), "schema")

    def test_role_objects_closed_and_unique(self):
        for value in (["response_horizon_basis"], [{"role": "response_horizon_basis"}],
                      [basis(None)], [basis("T1")], [basis("P100")], [dict(CONTEXT, endpoint_id="P1")],
                      [CONTEXT, CONTEXT], [basis("P1"), basis("P1")], [{"role": "numeric_casting_input"}],
                      [{"role": "observation_selection"}], [{"role": "chronological_stage_boundary"}], None):
            with self.subTest(value=value):
                self.check(draft(new_anchor(time_use_roles=value)), "schema")

    def test_calendar_context_does_not_select_or_prevent_a_numeric_input(self):
        a = new_anchor("casting_started", raw_time_text="本日", time_use_roles=[CONTEXT])
        for ids in ([], ["a2"]):
            r = draft(a, selected=ids)
            self.check(r)
            self.assertEqual(r["casting_input"]["selected_time_anchor_ids"], ids)

    def test_endpoint_resolution_even_in_a_draft(self):
        r = draft(new_anchor(time_use_roles=[basis("P1"), basis("P2")]))
        self.check(r, "basis_endpoint_not_found")
        r["prediction"]["endpoints"] = combined()["prediction"]["endpoints"]
        self.check(r)
        r["prediction"]["endpoints"].reverse()
        self.check(r)
        r["time_anchors"].append(new_anchor("casting_started", anchor_id="a3", time_use_roles=[basis("P2")]))
        self.check(r, "multiple_bases_for_endpoint")
        r["time_anchors"].pop()
        r["prediction"]["endpoints"][0]["endpoint_id"] = "P1"
        self.check(r, "basis_endpoint_ambiguous")

    def test_forecast_guard_and_target_ambiguity(self):
        for kind in ("target_event", "recorded", "result_first_known"):
            with self.subTest(kind=kind):
                a = new_anchor(kind, raw_time_text="事后登记")
                self.check(draft(a, selected=["a2"]), "non_input_time_anchor_selected")
                r = draft(dict(a, time_use_roles=[basis("P1")]))
                r["prediction"]["endpoints"] = combined()["prediction"]["endpoints"]
                self.check(r, "nonprospective_horizon_basis")
        a = new_anchor("event_occurrence", raw_time_text="对象事件", reference_role="target")
        self.check(draft(a, selected=["a2"]), review="verify_known_before_freeze:a2")

    def test_house_origin_neutral_or_sourced(self):
        self.check(draft(new_anchor()))
        for kind in ("unspecified_by_source", "unknown"):
            self.check(draft(new_anchor(house_origin_event_kind=kind, source_ref=None)))
        for kind in ("construction_started", "construction_completed", "first_occupied",
                     "formally_established", "other"):
            with self.subTest(kind=kind):
                a = new_anchor(house_origin_event_kind=kind, raw_time_text="synthetic:" + kind)
                self.check(draft(a), review="verify_source:a2:house_origin")
                self.check(draft(dict(a, source_ref=None)), "schema")
                self.check(draft(dict(a, evidence_status="inferred")), "schema")
        for kind in ("house_established_or_created", "tree_planting", "house_construction_start"):
            self.check(draft(new_anchor(kind, house_origin_event_kind="unspecified_by_source")), "schema")
        self.check(draft(new_anchor(house_origin_event_kind="move_in")), "schema")

    def test_expression_is_not_precision(self):
        examples = [("明日午时", "relative_day_part", "unknown"), ("十日内", "relative_duration", "day"),
                    ("冬夕酉时", "compound", "unknown"), ("冬夕", "seasonal_phrase", "unknown"),
                    ("次句", "sequence_position", "unknown"), ("两日至三日", "interval", "day"),
                    ("约十日", "approximate", "day"), ("时间不详", "unknown", "unknown")]
        for raw, form, precision in examples:
            with self.subTest(form=form):
                # Syntax probes, not claims that forecast phrases are observed events.
                a = new_anchor("other", raw_time_text=raw, time_expression_form=form, precision=precision)
                self.check(draft(a))
                self.check(draft(dict(a, precision="day", normalized_local_datetime="2026-12-28",
                                      calendar_basis="gregorian_civil")), "schema")
                a.pop("normalized_local_datetime")
                self.check(draft(a), "schema")
        self.check(draft(new_anchor(time_expression_form="relative_horizon")), "schema")

    def test_position_cannot_substitute_for_time_or_forecast(self):
        sequence = new_anchor("other", raw_time_text="次句", time_expression_form="sequence_position")
        self.check(draft(sequence, selected=["a2"]), "sequence_position_is_not_time")
        r = draft(dict(sequence, time_use_roles=[basis("P1")]))
        r["prediction"]["endpoints"] = combined()["prediction"]["endpoints"]
        self.check(r, "sequence_position_is_not_time")
        forecast = new_anchor("target_event", raw_time_text="明日午时", time_expression_form="relative_day_part")
        self.check(draft(forecast), "forecast_belongs_to_endpoint")

    def test_full_timestamps_and_unreadable_timezone(self):
        record = combined()
        for value in ("2027-01-32T08:00:00+08:00", "2027-01-01T08:00:00", "2027-01-01T08:00:00+08:70"):
            record["outcome"]["followup_cutoff"] = value
            self.check(record, "schema")
        record["outcome"]["followup_cutoff"] = "2027-01-01T00:00:00.123Z"
        self.check(record)
        # ZoneInfo implementations can return not-found or a directory I/O error.
        self.assertTrue(candidate.validate_record(draft(new_anchor(iana_timezone="America"))))

    def test_legacy_markers_are_local_to_each_anchor(self):
        legacy = new_anchor("target_event", raw_time_text="明日午时", precision="relative_horizon")
        old_house = new_anchor("house_construction_start", anchor_id="house")
        old_hour = new_anchor("casting_started", raw_time_text="冬夕酉时", anchor_id="winter",
                              precision="season_and_hour")
        modern = new_anchor(anchor_id="new", time_expression_form="unknown")
        flags = self.check(draft(legacy, old_house, old_hour, modern))
        self.assertTrue({"legacy_anchor:a2:target_event", "legacy_precision:a2:relative_horizon",
                         "legacy_precision:winter:season_and_hour",
                         "legacy_anchor:house:house_construction_start"} <= set(flags))
        for precision in ("relative_horizon", "season_and_hour", "interval", "approximate"):
            self.check(draft(dict(modern, precision=precision)), "schema")

    def test_inherited_anchor_guards(self):
        a = new_anchor("last_observed", time_expression_form="absolute_calendar", calendar_basis="gregorian_civil",
                       raw_time_text="2026-11-01 01:30", normalized_local_datetime="2026-11-01T01:30",
                       precision="minute", iana_timezone="America/New_York")
        self.check(draft(a), "time_anchor_ambiguous_local_datetime_requires_fold")
        self.check(draft(dict(a, dst_fold=1, utc_offset="-05:00")))
        self.check(draft(dict(a, dst_fold=0, utc_offset="-05:00")), "time_anchor_timezone_offset_mismatch")
        self.check(draft(dict(a, normalized_local_datetime="2026-03-08T02:30")),
                   "time_anchor_nonexistent_local_datetime")
        self.check(draft(dict(a, normalized_local_datetime="2026-02-30T12:00")),
                   "time_anchor_normalized_datetime_invalid")
        self.check(draft(dict(a, normalized_local_datetime="0001-01-01T00:00", iana_timezone="Asia/Shanghai")),
                   "time_out_of_representable_range")
        self.check(draft(a, a), "duplicate_time_anchor_id")
        self.check(draft(new_anchor(), selected=["line3"]), "selected_time_anchor_id_not_found")
        r = draft(new_anchor(), selected=["a2"])
        r["casting_input"]["mapping_policy_id"] = None
        self.check(r, "selected_time_anchors_require_mapping_policy_id")
        del r["casting_input"]["selected_time_anchor_ids"]
        self.check(r, "schema")

    def test_original_freeze_covers_all_candidate_dimensions(self):
        for mutation in ("selection", "swap", "house", "expression", "last_source", "drop_roles"):
            with self.subTest(mutation=mutation):
                r = combined()
                cast, house, last = r["time_anchors"]
                if mutation == "selection":
                    r["casting_input"]["observation_selection"] = selection("first_heard", "line1")
                elif mutation == "swap":
                    cast["time_use_roles"][1], last["time_use_roles"][0] = basis("P2"), basis("P1")
                elif mutation == "house":
                    house["house_origin_event_kind"] = "unknown"
                elif mutation == "expression":
                    house["time_expression_form"] = "approximate"
                elif mutation == "last_source":
                    last["source_ref"] = "synthetic:different"
                else:
                    del last["time_use_roles"]
                self.check(r, "freeze_payload_hash_mismatch", sequences=INDEX)

    def test_forecast_occurrence_outcome_and_cutoff_are_not_interchangeable(self):
        r = combined()
        digest = r["freeze"]["payload_sha256"]
        r["outcome"].update(observed_at="2027-01-04T08:00:00+08:00",
                            followup_cutoff="2027-04-02T08:00:00+08:00")
        self.check(r)
        self.assertEqual(fixtures.b1034.freeze_digest(r), digest)
        r["observation"]["event_observed_at"] = "2027-01-02T08:00:00+08:00"
        self.check(r, "freeze_payload_hash_mismatch")
        r = combined()
        r["prediction"]["endpoints"][0]["observation_window"]["end"] = "2027-04-02T08:00:00+08:00"
        self.check(r, "freeze_payload_hash_mismatch")
        r = combined()
        r["outcome"]["observed_at"] = "2026-12-27T19:00:00+08:00"
        self.check(r, "outcome_precedes_prediction_freeze")

    def test_cli_rejects_duplicate_members_and_non_json_numbers(self):
        for raw in ('{"a":1,"a":2}', '{"x":NaN}'):
            p = subprocess.run([sys.executable, candidate.__file__, "-"], input=raw, text=True,
                               stdout=subprocess.PIPE, check=False)
            self.assertEqual(p.returncode, 1)
            self.assertEqual(json.loads(p.stdout)["errors"], ["unreadable_or_invalid_json"])
