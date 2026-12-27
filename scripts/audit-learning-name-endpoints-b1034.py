#!/usr/bin/env python3
"""B1034 prospective-record boundary validator; no hexagram interpretation or prediction scoring."""
from __future__ import annotations
import copy
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json"
TEMPLATE_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json"
TASKS = {"求名", "入学", "求谋"}
FORBIDDEN_KEYS = {"name", "client_name", "phone", "address", "id_number", "account_number", "email", "passport"}

ANCHOR_TYPES = {
    "event_occurrence","first_observed","question_formed","casting_started","object_birth",
    "object_purchase","house_construction_start","tree_planting","object_completed_or_placed",
    "message_sent","message_received","target_event","result_first_known","recorded","other","unknown"
}
ANCHOR_PRECISIONS = {
    "year","month","day","hour","minute","second","season_and_hour","relative_horizon",
    "interval","approximate","unknown"
}
ANCHOR_CALENDAR_BASES = {
    "traditional_lunisolar","sexagenary_label","seasonal_phrase","gregorian_civil","other","unknown"
}
ANCHOR_REFERENCE_ROLES = {
    "querent","observer","target","object","event_location","sender","receiver","record_keeper","unknown"
}
ANCHOR_EVIDENCE_STATUSES = {
    "original_page_explicit","inherited_original_page","modern_transcription","documented",
    "reported","inferred","unknown"
}
ANCHOR_REQUIRED_FIELDS = {
    "anchor_id","anchor_type","raw_time_text","precision","reference_role","evidence_status"
}
ANCHOR_ALLOWED_FIELDS = ANCHOR_REQUIRED_FIELDS | {
    "normalized_local_datetime","calendar_basis","iana_timezone","utc_offset","dst_fold","source_ref"
}
LOCAL_TIME_FORMATS = {
    "year": (r"^\d{4}$", "%Y"),
    "month": (r"^\d{4}-\d{2}$", "%Y-%m"),
    "day": (r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"),
    "hour": (r"^\d{4}-\d{2}-\d{2}T\d{2}$", "%Y-%m-%dT%H"),
    "minute": (r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$", "%Y-%m-%dT%H:%M"),
    "second": (r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$", "%Y-%m-%dT%H:%M:%S")
}
ANCHOR_TIME_PRECISIONS = {"hour","minute","second"}
NON_INPUT_ANCHOR_TYPES = {"target_event","result_first_known","recorded"}

def valid_anchor_utc_offset(value):
    if not isinstance(value, str):
        return False
    if value == "Z":
        return True
    match = re.fullmatch(r"([+-])(\d{2}):(\d{2})", value)
    if not match:
        return False
    hours, minutes = int(match.group(2)), int(match.group(3))
    return minutes <= 59 and (hours < 14 or (hours == 14 and minutes == 0))

def time_anchor_errors(anchor):
    errors = []
    if not isinstance(anchor, dict):
        return ["time_anchor_must_be_object"]
    if set(anchor) - ANCHOR_ALLOWED_FIELDS:
        errors.append("unknown_time_anchor_field")
    for field in ANCHOR_REQUIRED_FIELDS:
        if field not in anchor:
            errors.append("missing_time_anchor_field:" + field)
    anchor_id = anchor.get("anchor_id")
    if not isinstance(anchor_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", anchor_id):
        errors.append("invalid_time_anchor_id")
    anchor_type = anchor.get("anchor_type")
    if not isinstance(anchor_type, str) or anchor_type not in ANCHOR_TYPES:
        errors.append("invalid_time_anchor_type")
    raw = anchor.get("raw_time_text")
    if not isinstance(raw, str) or not raw.strip() or len(raw) > 200:
        errors.append("invalid_time_anchor_raw_text")
    precision = anchor.get("precision")
    if not isinstance(precision, str) or precision not in ANCHOR_PRECISIONS:
        errors.append("invalid_time_anchor_precision")
    calendar_basis = anchor.get("calendar_basis")
    if calendar_basis is not None and (not isinstance(calendar_basis, str) or calendar_basis not in ANCHOR_CALENDAR_BASES):
        errors.append("invalid_time_anchor_calendar_basis")
    reference_role = anchor.get("reference_role")
    if not isinstance(reference_role, str) or reference_role not in ANCHOR_REFERENCE_ROLES:
        errors.append("invalid_time_anchor_reference_role")
    evidence_status = anchor.get("evidence_status")
    if not isinstance(evidence_status, str) or evidence_status not in ANCHOR_EVIDENCE_STATUSES:
        errors.append("invalid_time_anchor_evidence_status")
    source_ref = anchor.get("source_ref")
    if source_ref is not None and (not isinstance(source_ref, str) or not source_ref.strip() or len(source_ref) > 160):
        errors.append("invalid_time_anchor_source_ref")

    normalized = anchor.get("normalized_local_datetime")
    naive = None
    if normalized is not None:
        if not isinstance(normalized, str) or not isinstance(precision, str) or precision not in LOCAL_TIME_FORMATS:
            errors.append("time_anchor_normalized_precision_mismatch")
        else:
            pattern, fmt = LOCAL_TIME_FORMATS[precision]
            if not re.fullmatch(pattern, normalized):
                errors.append("time_anchor_normalized_precision_mismatch")
            else:
                try:
                    naive = datetime.strptime(normalized, fmt)
                except ValueError:
                    errors.append("time_anchor_normalized_datetime_invalid")
        if calendar_basis in (None, "unknown"):
            errors.append("time_anchor_normalized_requires_calendar_basis")

    zone_name = anchor.get("iana_timezone")
    zone = None
    if zone_name is not None:
        if not isinstance(zone_name, str) or not zone_name.strip():
            errors.append("invalid_time_anchor_iana_timezone")
        else:
            try:
                zone = ZoneInfo(zone_name)
            except (ZoneInfoNotFoundError, ValueError):
                errors.append("unknown_time_anchor_iana_timezone")

    offset = anchor.get("utc_offset")
    offset_valid = offset is None or valid_anchor_utc_offset(offset)
    if not offset_valid:
        errors.append("invalid_time_anchor_utc_offset")
    if offset is not None:
        if naive is None:
            errors.append("time_anchor_utc_offset_requires_normalized_time")
        elif precision not in ANCHOR_TIME_PRECISIONS:
            errors.append("time_anchor_utc_offset_requires_time_precision")

    fold_raw = anchor.get("dst_fold")
    fold = None
    if fold_raw is not None:
        if type(fold_raw) is not int or fold_raw not in (0, 1):
            errors.append("invalid_time_anchor_dst_fold")
        else:
            fold = fold_raw
        if zone is None or naive is None or precision not in ANCHOR_TIME_PRECISIONS:
            errors.append("time_anchor_dst_fold_requires_iana_timezone_and_time")

    if zone is not None and naive is not None and precision in ANCHOR_TIME_PRECISIONS:
        candidates = []
        for candidate_fold in (0, 1):
            candidate = naive.replace(tzinfo=zone, fold=candidate_fold)
            round_trip = candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
            instant = candidate.astimezone(timezone.utc)
            if round_trip == naive and all(existing[1] != instant for existing in candidates):
                candidates.append((candidate_fold, instant, candidate))
        selected = None
        if not candidates:
            errors.append("time_anchor_nonexistent_local_datetime")
        elif len(candidates) > 1:
            if fold not in (0, 1):
                errors.append("time_anchor_ambiguous_local_datetime_requires_fold")
            else:
                selected = next((item for item in candidates if item[0] == fold), None)
                if selected is None:
                    errors.append("time_anchor_dst_fold_not_found")
        else:
            if fold is not None:
                errors.append("time_anchor_dst_fold_not_applicable")
            selected = candidates[0]
        if selected is not None and offset_valid and offset is not None:
            actual = selected[2].strftime("%z")
            actual = actual[:3] + ":" + actual[3:] if actual else None
            expected = "+00:00" if offset == "Z" else offset
            if actual != expected:
                errors.append("time_anchor_timezone_offset_mismatch")
    return errors

def validate_time_anchors(record):
    casting = record.get("casting_input")
    if not isinstance(casting, dict):
        return ["time_anchor_casting_input_invalid"]
    has_anchors = "time_anchors" in record
    has_selected = "selected_time_anchor_ids" in casting
    if not has_anchors and not has_selected:
        return []
    errors = []
    if has_anchors and not has_selected:
        errors.append("selected_time_anchor_ids_required_when_time_anchors_present")
    if has_selected and not has_anchors:
        errors.append("time_anchors_required_when_selected_ids_present")
    anchors = record.get("time_anchors")
    selected = casting.get("selected_time_anchor_ids")
    if not isinstance(anchors, list):
        errors.append("time_anchors_must_be_array")
        anchors = []
    if not isinstance(selected, list):
        errors.append("selected_time_anchor_ids_must_be_array")
        selected = []
    if len(anchors) > 32:
        errors.append("too_many_time_anchors")
    if len(selected) > 32:
        errors.append("too_many_selected_time_anchor_ids")

    anchor_map = {}
    for item in anchors:
        errors.extend(time_anchor_errors(item))
        if isinstance(item, dict):
            anchor_id = item.get("anchor_id")
            if isinstance(anchor_id, str) and anchor_id:
                if anchor_id in anchor_map:
                    errors.append("duplicate_time_anchor_id")
                else:
                    anchor_map[anchor_id] = item

    if any(not isinstance(item, str) for item in selected):
        errors.append("invalid_selected_time_anchor_id")
    if len(selected) != len(set(item for item in selected if isinstance(item, str))):
        errors.append("duplicate_selected_time_anchor_id")
    mapping_policy_id = casting.get("mapping_policy_id")
    if selected and not (isinstance(mapping_policy_id, str) and mapping_policy_id.strip()):
        errors.append("selected_time_anchors_require_mapping_policy_id")
    if has_anchors and casting.get("method") == "date_time" and not selected:
        errors.append("date_time_method_requires_selected_time_anchor")
    for anchor_id in selected:
        if not isinstance(anchor_id, str):
            continue
        item = anchor_map.get(anchor_id)
        if item is None:
            errors.append("selected_time_anchor_id_not_found")
        elif isinstance(item.get("anchor_type"), str) and item.get("anchor_type") in NON_INPUT_ANCHOR_TYPES:
            errors.append("non_input_time_anchor_selected")
    return errors


def parse_dt(value):
    if not isinstance(value, str):
        raise ValueError("datetime must be text")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def walk_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_keys(child)

def freeze_payload(record):
    excluded = {"record_state", "freeze", "outcome", "evaluation", "audit_trail"}
    return {key: value for key, value in record.items() if key not in excluded}

def canonical_digest(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()

def freeze_digest(record):
    return canonical_digest(freeze_payload(record))

def audit_event_digest(event):
    payload = {key: value for key, value in event.items() if key != "event_hash"}
    return canonical_digest(payload)

def valid_audit_chain(events):
    previous = None
    for event in events:
        if event.get("previous_hash") != previous:
            return False
        if event.get("event_hash") != audit_event_digest(event):
            return False
        previous = event["event_hash"]
    return True

def timezone_errors(calendar):
    errors = []
    value = calendar.get("civil_datetime")
    zone_name = calendar.get("iana_timezone")
    if not value or not zone_name:
        return errors
    try:
        parsed = parse_dt(value)
        zone = ZoneInfo(zone_name)
        naive = parsed.replace(tzinfo=None)
        candidates = []
        for fold in (0, 1):
            candidate = naive.replace(tzinfo=zone, fold=fold)
            round_trip = candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
            if round_trip == naive:
                instant = candidate.astimezone(timezone.utc)
                if instant not in candidates:
                    candidates.append(instant)
        if not candidates:
            errors.append("nonexistent_local_datetime")
            return errors
        fold = calendar.get("dst_fold")
        if len(candidates) > 1 and fold not in (0, 1):
            errors.append("ambiguous_local_datetime_requires_fold")
            return errors
        selected = naive.replace(tzinfo=zone, fold=fold if fold in (0, 1) else 0)
        if selected.utcoffset() != parsed.utcoffset():
            errors.append("timezone_offset_mismatch")
        offset = selected.strftime("%z")
        normalized = offset[:3] + ":" + offset[3:] if offset else None
        if calendar.get("utc_offset") and normalized != calendar.get("utc_offset"):
            errors.append("calendar_utc_offset_mismatch")
    except ZoneInfoNotFoundError:
        errors.append("unknown_iana_timezone")
    except (TypeError, ValueError, OverflowError):
        errors.append("invalid_calendar_datetime")
    return errors

def validate_record(record):
    errors = []
    required = ("schema_version","record_id","study_mode","record_state","anonymized","consent_status",
                "task_context","question","observation","calendar_representation","casting_input","chart",
                "source_binding","prediction","eligibility","freeze","outcome","evaluation","audit_trail")
    for key in required:
        if key not in record:
            errors.append("missing:" + key)
    if errors:
        return errors
    if record.get("anonymized") is not True:
        errors.append("record_must_be_anonymized")
    if FORBIDDEN_KEYS & set(walk_keys(record)):
        errors.append("direct_identifier_key_forbidden")
    errors.extend(validate_time_anchors(record))

    mode = record["study_mode"]
    state = record["record_state"]
    task = record["task_context"].get("task")
    eligibility = record["eligibility"].get("status")
    prediction = record["prediction"]
    outcome = record["outcome"]
    evaluation = record["evaluation"].get("status")

    if eligibility == "eligible" and record.get("consent_status") != "opt_in":
        errors.append("prospective_requires_opt_in")
    if mode == "retrospective" and eligibility == "eligible":
        errors.append("retrospective_cannot_enter_prospective_validation")
    if mode == "synthetic":
        if eligibility == "eligible":
            errors.append("synthetic_cannot_count_as_validation")
        if outcome.get("evidence_level") != "synthetic":
            errors.append("synthetic_record_must_be_marked_synthetic")

    endpoints = prediction.get("endpoints", [])
    primary = [x for x in endpoints if x.get("primary") is True]
    if eligibility == "eligible" or state == "pre_registered":
        if mode != "prospective":
            errors.append("eligible_requires_prospective_mode")
        if task not in TASKS:
            errors.append("eligible_requires_defined_task")
        context = record["task_context"]
        if context.get("baseline_status") in (None, "", "unknown"):
            errors.append("eligible_requires_baseline_status")
        if not context.get("baseline_description"):
            errors.append("eligible_requires_baseline_description")
        if not record["question"].get("target_event"):
            errors.append("eligible_requires_target_event")
        stakeholders = context.get("stakeholders", [])
        stakeholder_ids = {x.get("stakeholder_id") for x in stakeholders}
        if len(stakeholders) < 1:
            errors.append("eligible_requires_stakeholder")
        if context.get("primary_stakeholder_id") not in stakeholder_ids:
            errors.append("primary_stakeholder_not_registered")
        if len(primary) != 1:
            errors.append("exactly_one_primary_endpoint_required")
        ids = [x.get("endpoint_id") for x in endpoints]
        if len(ids) != len(set(ids)):
            errors.append("duplicate_endpoint_id")
        for endpoint in endpoints:
            if endpoint.get("stakeholder_id") not in stakeholder_ids:
                errors.append("endpoint_stakeholder_not_registered")
                break
            window = endpoint.get("observation_window", {})
            try:
                start, end = parse_dt(window.get("start")), parse_dt(window.get("end"))
                if start >= end:
                    errors.append("observation_window_not_increasing")
                if not isinstance(window.get("start_inclusive"), bool) or not isinstance(window.get("end_inclusive"), bool):
                    errors.append("window_boundary_policy_required")
            except (TypeError, ValueError):
                errors.append("fixed_observation_window_required")
                break
        if prediction.get("expected_status") == "unknown":
            errors.append("eligible_requires_falsifiable_expected_status")
        if not prediction.get("prediction_text"):
            errors.append("eligible_requires_prediction_text")
        calendar = record["calendar_representation"]
        if not calendar.get("civil_datetime") or not calendar.get("iana_timezone"):
            errors.append("eligible_requires_raw_datetime_and_timezone")
        errors.extend(timezone_errors(calendar))
        casting = record["casting_input"]
        if casting.get("method") == "unknown" or not casting.get("method_version"):
            errors.append("eligible_requires_method_version")
        if casting.get("method") == "date_time" and not casting.get("raw_inputs", {}).get("date_time_input"):
            errors.append("eligible_requires_raw_casting_datetime")
        if not record["chart"].get("chart_frozen_at"):
            errors.append("eligible_requires_frozen_chart")
        freeze = record["freeze"]
        if not freeze.get("frozen_at") or not re.fullmatch(r"[a-f0-9]{64}", freeze.get("payload_sha256") or ""):
            errors.append("eligible_requires_freeze_timestamp_and_sha256")
        elif freeze.get("payload_sha256") != freeze_digest(record):
            errors.append("freeze_payload_hash_mismatch")
        source = record["source_binding"]
        if source.get("evidence_status") == "unresolved" and (source.get("candidate_variant_locked") is not True or not source.get("reading_variant_id")):
            errors.append("unresolved_variant_must_be_locked_or_abstain")
        try:
            registered = parse_dt(freeze.get("registered_at"))
            frozen = parse_dt(freeze.get("frozen_at"))
            chart_frozen = parse_dt(record["chart"].get("chart_frozen_at"))
            if registered > frozen or chart_frozen > frozen:
                errors.append("freeze_chronology_invalid")
            observed_at = outcome.get("observed_at")
            if observed_at and parse_dt(observed_at) < frozen:
                errors.append("outcome_precedes_prediction_freeze")
        except (TypeError, ValueError):
            errors.append("freeze_timestamp_invalid")

    if state == "pre_registered" and eligibility != "eligible":
        errors.append("pre_registered_state_requires_eligible_status")
    if state == "abstained":
        if eligibility != "abstained" or not record["eligibility"].get("reason") or not prediction.get("abstention_reason"):
            errors.append("abstention_requires_reason")
    if state == "not_testable" and (eligibility != "not_testable" or not record["eligibility"].get("reason")):
        errors.append("not_testable_requires_reason")

    observed = outcome.get("observed_status")
    if observed in {"pending","unknown","not_observed","censored"} and evaluation in {"hit","miss"}:
        errors.append("unknown_or_missing_outcome_cannot_be_hit_or_miss")
    if observed == "partial" and evaluation in {"hit","miss"}:
        errors.append("partial_outcome_cannot_be_binary_scored")
    if state == "adjudicated" and evaluation == "pending":
        errors.append("adjudicated_state_requires_completed_review")
    if record.get("audit_trail") and not valid_audit_chain(record["audit_trail"]):
        errors.append("audit_trail_hash_chain_invalid")
    if "probability" in prediction or "overall_good_bad_score" in record:
        errors.append("no_probability_or_global_good_bad_score")
    return errors

def self_test(schema, template):
    checks = {}
    checks["schema_2020_12"] = schema.get("$schema", "").endswith("2020-12/schema")
    checks["draft_template_is_not_testable"] = template["record_state"] == "draft" and template["eligibility"]["status"] == "not_testable"
    checks["template_passes_draft_validation"] = not validate_record(template)
    checks["schema_has_separate_observation_calendar_input_chart_outcome_layers"] = all(
        key in schema["properties"] for key in ("observation","calendar_representation","casting_input","chart","outcome"))
    checks["schema_does_not_define_probability_or_global_score"] = not ({"probability","overall_good_bad_score"} & set(walk_keys(schema)))
    checks["schema_has_no_direct_identifier_fields"] = not (FORBIDDEN_KEYS & set(walk_keys(schema)))

    valid = copy.deepcopy(template)
    valid.update({"record_id":"MH-OBS-TEST-0001","record_state":"pre_registered","study_mode":"prospective","consent_status":"opt_in"})
    valid["task_context"].update({
        "task":"求名","task_subtype":"position_attainment","querent_role":"self","target_role":"seeker",
        "baseline_status":"seeking_position","baseline_description":"登记时尚未取得目标职位",
        "preference_direction":"seek","primary_stakeholder_id":"S1",
        "stakeholders":[{"stakeholder_id":"S1","role":"querent","preference_direction":"seek","baseline_status":"seeking_position","baseline_description":"尚未取得职位"}]
    })
    valid["question"].update({"anonymized_summary":"求问目标职位是否获得正式任命","target_event":"收到指定职位的正式任命通知","success_definition":"观察窗内收到正式书面任命"})
    valid["observation"].update({"source_type":"direct","observer_role":"querent","event_observed_at":"2026-12-27T19:50:00+08:00","first_observed_at":"2026-12-27T19:50:00+08:00","recorded_at":"2026-12-27T19:51:00+08:00","temporal_relation_to_casting":"before_question","event_category":"ordinary_event","redacted_description":"合成观察夹具"})
    valid["calendar_representation"].update({"civil_datetime":"2026-12-27T20:00:00+08:00","iana_timezone":"Asia/Shanghai","utc_offset":"+08:00","dst_status":"no","calendar_system":"gregorian","civil_date":"2026-12-27","day_boundary_policy":"civil_midnight","reference_person":"querent","dst_fold":None,"timezone_database_version":"fixture-tzdb"})
    valid["casting_input"].update({"method":"date_time","method_version":"fixture-v1","time_input_policy":"civil_clock"})
    valid["casting_input"]["raw_inputs"]["date_time_input"] = "2026-12-27T20:00:00+08:00"
    valid["chart"].update({"main_hexagram":"测试卦","body_trigram":"乾","use_trigram":"坤","moving_line":2,"chart_frozen_at":"2026-12-27T20:00:10+08:00"})
    valid["source_binding"].update({"source_id":"MH-S-0036","witness_id":"Keio","audit_id":"B1034-test","clause_id":"test","reading_variant_id":"locked-v1","evidence_status":"verified_original_page"})
    valid["prediction"].update({
        "endpoints":[{"endpoint_id":"P1","primary":True,"stakeholder_id":"S1","phase":"after","endpoint_type":"occurrence","definition":"收到正式任命通知","unit":"binary","observation_rule":"以正式任命文件为准","preference_direction":"seek","observation_window":{"start":"2026-12-27T20:00:00+08:00","end":"2027-03-27T20:00:00+08:00","timezone":"Asia/Shanghai","target_event":"正式任命通知","start_inclusive":True,"end_inclusive":False}}],
        "expected_status":"occurs","literal_modality":"可成而迟","prediction_text":"在固定观察窗内收到正式任命通知"
    })
    valid["eligibility"].update({"status":"eligible","reason":"合成结构夹具"})
    valid["freeze"].update({"registered_at":"2026-12-27T20:00:00+08:00","frozen_at":"2026-12-27T20:01:00+08:00","payload_sha256":None})
    valid["freeze"]["payload_sha256"] = freeze_digest(valid)
    checks["valid_preregistered_fixture_passes"] = not validate_record(valid)

    retrospective = copy.deepcopy(valid); retrospective["study_mode"] = "retrospective"
    checks["retrospective_not_eligible"] = "retrospective_cannot_enter_prospective_validation" in validate_record(retrospective)
    synthetic = copy.deepcopy(valid); synthetic["study_mode"] = "synthetic"; synthetic["outcome"]["evidence_level"] = "synthetic"
    checks["synthetic_not_validation"] = "synthetic_cannot_count_as_validation" in validate_record(synthetic)
    no_primary = copy.deepcopy(valid); no_primary["prediction"]["endpoints"][0]["primary"] = False
    checks["missing_primary_rejected"] = "exactly_one_primary_endpoint_required" in validate_record(no_primary)
    two_primary = copy.deepcopy(valid); two_primary["prediction"]["endpoints"].append(copy.deepcopy(two_primary["prediction"]["endpoints"][0])); two_primary["prediction"]["endpoints"][1]["endpoint_id"] = "P2"
    checks["two_primary_rejected"] = "exactly_one_primary_endpoint_required" in validate_record(two_primary)
    no_baseline = copy.deepcopy(valid); no_baseline["task_context"]["baseline_status"] = "unknown"
    checks["unknown_baseline_rejected"] = "eligible_requires_baseline_status" in validate_record(no_baseline)
    no_window = copy.deepcopy(valid); no_window["prediction"]["endpoints"][0]["observation_window"]["end"] = None
    checks["missing_window_rejected"] = "fixed_observation_window_required" in validate_record(no_window)
    reverse_window = copy.deepcopy(valid); reverse_window["prediction"]["endpoints"][0]["observation_window"]["start"] = "2027-04-01T00:00:00+08:00"
    checks["reverse_window_rejected"] = "observation_window_not_increasing" in validate_record(reverse_window)
    unresolved = copy.deepcopy(valid); unresolved["source_binding"].update({"evidence_status":"unresolved","candidate_variant_locked":False})
    checks["unlocked_variant_rejected"] = "unresolved_variant_must_be_locked_or_abstain" in validate_record(unresolved)
    locked = copy.deepcopy(unresolved); locked["source_binding"]["candidate_variant_locked"] = True
    locked["freeze"]["payload_sha256"] = freeze_digest(locked)
    checks["locked_variant_accepted"] = "unresolved_variant_must_be_locked_or_abstain" not in validate_record(locked)
    unknown_hit = copy.deepcopy(valid); unknown_hit["outcome"].update({"observed_status":"unknown","evidence_level":"none"}); unknown_hit["evaluation"]["status"] = "hit"
    checks["unknown_not_hit"] = "unknown_or_missing_outcome_cannot_be_hit_or_miss" in validate_record(unknown_hit)
    not_observed_miss = copy.deepcopy(valid); not_observed_miss["outcome"]["observed_status"] = "not_observed"; not_observed_miss["evaluation"]["status"] = "miss"
    checks["not_observed_not_miss"] = "unknown_or_missing_outcome_cannot_be_hit_or_miss" in validate_record(not_observed_miss)
    partial_binary = copy.deepcopy(valid); partial_binary["outcome"]["observed_status"] = "partial"; partial_binary["evaluation"]["status"] = "hit"
    checks["partial_not_binary"] = "partial_outcome_cannot_be_binary_scored" in validate_record(partial_binary)
    abstained = copy.deepcopy(template); abstained["record_state"] = "abstained"; abstained["eligibility"].update({"status":"abstained","reason":"条文异读未锁定"}); abstained["prediction"]["abstention_reason"] = "条文异读未锁定"
    checks["abstention_with_reason_passes"] = not validate_record(abstained)
    no_abstention_reason = copy.deepcopy(abstained); no_abstention_reason["prediction"]["abstention_reason"] = None
    checks["abstention_without_reason_rejected"] = "abstention_requires_reason" in validate_record(no_abstention_reason)
    pii = copy.deepcopy(template); pii["question"]["name"] = "not allowed"
    checks["identifier_key_rejected"] = "direct_identifier_key_forbidden" in validate_record(pii)
    preference = copy.deepcopy(valid); preference["task_context"]["preference_direction"] = "avoid"; preference["outcome"]["observed_status"] = "occurred"
    checks["preference_does_not_rewrite_event_fact"] = preference["outcome"]["observed_status"] == "occurred" and preference["task_context"]["preference_direction"] == "avoid"
    second_party = copy.deepcopy(valid)
    second_party["task_context"]["stakeholders"].append({"stakeholder_id":"S2","role":"third_party","preference_direction":"avoid","baseline_status":"not_in_office","baseline_description":"第三方登记基线"})
    second_party["prediction"]["endpoints"].append({"endpoint_id":"P2","primary":False,"stakeholder_id":"S2","phase":"after","endpoint_type":"loss","definition":"第三方未承担额外损失","unit":"binary","observation_rule":"按预先定义的损失事件核验","preference_direction":"avoid","observation_window":{"start":"2026-12-27T20:00:00+08:00","end":"2027-03-27T20:00:00+08:00","timezone":"Asia/Shanghai","target_event":"第三方损失","start_inclusive":True,"end_inclusive":False}})
    second_party["freeze"]["payload_sha256"] = freeze_digest(second_party)
    checks["stakeholder_endpoints_remain_separate"] = not validate_record(second_party)


    missing_consent = copy.deepcopy(valid); missing_consent["consent_status"] = "pending"
    checks["consent_required_for_eligible"] = "prospective_requires_opt_in" in validate_record(missing_consent)
    missing_variant_id = copy.deepcopy(valid); missing_variant_id["source_binding"].update({"evidence_status":"unresolved","candidate_variant_locked":True,"reading_variant_id":None})
    checks["locked_variant_requires_variant_id"] = "unresolved_variant_must_be_locked_or_abstain" in validate_record(missing_variant_id)
    no_boundary_policy = copy.deepcopy(valid); no_boundary_policy["prediction"]["endpoints"][0]["observation_window"].pop("start_inclusive")
    checks["window_boundary_policy_required"] = "window_boundary_policy_required" in validate_record(no_boundary_policy)
    dst_gap = copy.deepcopy(valid); dst_gap["calendar_representation"].update({"civil_datetime":"2026-03-08T02:30:00-05:00","iana_timezone":"America/New_York","utc_offset":"-05:00","dst_status":"yes","dst_fold":None})
    dst_gap["freeze"]["payload_sha256"] = freeze_digest(dst_gap)
    checks["nonexistent_dst_local_time_rejected"] = "nonexistent_local_datetime" in validate_record(dst_gap)
    dst_ambiguous = copy.deepcopy(valid); dst_ambiguous["calendar_representation"].update({"civil_datetime":"2026-11-01T01:30:00-04:00","iana_timezone":"America/New_York","utc_offset":"-04:00","dst_status":"yes","dst_fold":None})
    dst_ambiguous["freeze"]["payload_sha256"] = freeze_digest(dst_ambiguous)
    checks["ambiguous_dst_time_requires_fold"] = "ambiguous_local_datetime_requires_fold" in validate_record(dst_ambiguous)
    dst_fold = copy.deepcopy(dst_ambiguous); dst_fold["calendar_representation"]["dst_fold"] = 0
    dst_fold["freeze"]["payload_sha256"] = freeze_digest(dst_fold)
    checks["explicit_dst_fold_resolves_ambiguous_time"] = "ambiguous_local_datetime_requires_fold" not in validate_record(dst_fold)
    changed_target = copy.deepcopy(valid); changed_target["question"]["target_event"] = "事后更换的目标事件"
    checks["target_change_invalidates_freeze"] = "freeze_payload_hash_mismatch" in validate_record(changed_target)
    outcome_update = copy.deepcopy(valid); outcome_update["outcome"].update({"observed_status":"occurred","observed_at":"2027-01-03T10:00:00+08:00","evidence_level":"documented"})
    checks["outcome_update_does_not_change_freeze"] = "freeze_payload_hash_mismatch" not in validate_record(outcome_update)
    event = {"at":"2026-12-27T20:02:00+08:00","action":"freeze","reason":"synthetic audit event","affected_paths":["prediction"],"change_digest":"b"*64,"previous_hash":None}
    event["event_hash"] = audit_event_digest(event)
    checks["single_audit_event_hash_valid"] = valid_audit_chain([event])
    event2 = {"at":"2026-12-27T20:03:00+08:00","action":"outcome_update","reason":"synthetic outcome update","affected_paths":["outcome"],"change_digest":"c"*64,"previous_hash":event["event_hash"]}
    event2["event_hash"] = audit_event_digest(event2)
    checks["append_only_audit_chain_valid"] = valid_audit_chain([event,event2])
    tampered = copy.deepcopy(event2); tampered["reason"] = "tampered"
    checks["tampered_audit_event_rejected"] = not valid_audit_chain([event,tampered])

    return {"status":"PASS" if all(checks.values()) else "FAIL","passed":sum(checks.values()),"total":len(checks),"checks":checks}

def main():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    template = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
    result = self_test(schema, template)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)

if __name__ == "__main__":
    main()
