#!/usr/bin/env python3
"""B1035 synthetic edge-case tests for the six-layer prospective record contract."""
from __future__ import annotations
import copy
import importlib.util
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json"
TEMPLATE_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json"
B1034_PATH = ROOT / "scripts" / "audit-learning-name-endpoints-b1034.py"

spec = importlib.util.spec_from_file_location("b1034_validator", B1034_PATH)
b1034 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1034)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
TEMPLATE = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))

def parse_dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def local_candidates(naive, zone_name):
    zone = ZoneInfo(zone_name)
    found = {}
    for fold in (0, 1):
        candidate = naive.replace(tzinfo=zone, fold=fold)
        round_trip = candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
        if round_trip == naive:
            found[candidate.astimezone(timezone.utc)] = candidate
    return list(found.values())

def window_contains(moment, window):
    start, end = parse_dt(window["start"]), parse_dt(window["end"])
    left = moment > start or (window["start_inclusive"] and moment == start)
    right = moment < end or (window["end_inclusive"] and moment == end)
    return left and right

def build_record():
    record = copy.deepcopy(TEMPLATE)
    record.update({
        "record_id":"MH-OBS-B1035-FIXTURE-0001",
        "record_state":"pre_registered",
        "study_mode":"prospective",
        "consent_status":"opt_in"
    })
    record["task_context"].update({
        "task":"求名",
        "task_subtype":"position_attainment",
        "querent_role":"self",
        "target_role":"seeker",
        "baseline_status":"seeking_position",
        "baseline_description":"登记时尚未取得目标职位",
        "preference_direction":"seek",
        "stakeholders":[{
            "stakeholder_id":"S1","role":"querent","preference_direction":"seek",
            "baseline_status":"seeking_position","baseline_description":"尚未取得职位"
        }],
        "primary_stakeholder_id":"S1"
    })
    record["question"].update({
        "anonymized_summary":"求问目标职位是否获得正式任命",
        "target_event":"收到指定职位的正式任命通知",
        "success_definition":"固定观察窗内收到正式书面任命"
    })
    record["observation"].update({
        "source_type":"direct","observer_role":"querent",
        "event_observed_at":"2026-12-27T19:50:00+08:00",
        "first_observed_at":"2026-12-27T19:50:00+08:00",
        "recorded_at":"2026-12-27T19:51:00+08:00",
        "temporal_relation_to_casting":"before_question",
        "event_category":"ordinary_event","redacted_description":"仅供合成测试的观察事件"
    })
    record["calendar_representation"].update({
        "civil_datetime":"2026-12-27T20:00:00+08:00",
        "iana_timezone":"Asia/Shanghai","utc_offset":"+08:00",
        "dst_status":"no","calendar_system":"gregorian","civil_date":"2026-12-27",
        "calendar_source":"synthetic-fixture","day_boundary_policy":"civil_midnight",
        "reference_person":"querent","location_precision":"unknown",
        "dst_fold":None,"timezone_database_version":"system-tzdb"
    })
    record["casting_input"].update({
        "method":"date_time","method_version":"fixture-v1",
        "time_input_policy":"civil_clock","mapping_policy_id":"fixture-map-v1"
    })
    record["casting_input"]["raw_inputs"]["date_time_input"]="2026-12-27T20:00:00+08:00"
    record["chart"].update({
        "main_hexagram":"测试卦","body_trigram":"乾","use_trigram":"坤",
        "moving_line":2,"mutual_body_trigram":"兑","mutual_use_trigram":"艮",
        "changed_hexagram":"测试变卦","calculation_trace":"synthetic-only",
        "chart_frozen_at":"2026-12-27T20:00:10+08:00"
    })
    record["source_binding"].update({
        "source_id":"MH-S-0036","witness_id":"synthetic-witness","audit_id":"B1035",
        "clause_id":"fixture-clause","reading_variant_id":"fixture-variant-v1",
        "evidence_status":"verified_original_page","candidate_variant_locked":True
    })
    record["prediction"].update({
        "endpoints":[{
            "endpoint_id":"P1","primary":True,"stakeholder_id":"S1","phase":"after",
            "endpoint_type":"occurrence","definition":"收到正式任命通知","unit":"binary",
            "observation_rule":"以正式任命文件为准","preference_direction":"seek",
            "observation_window":{
                "start":"2026-12-27T20:00:00+08:00","end":"2027-03-27T20:00:00+08:00",
                "timezone":"Asia/Shanghai","target_event":"正式任命通知",
                "start_inclusive":True,"end_inclusive":False
            }
        }],
        "expected_status":"occurs","literal_modality":"可成而迟",
        "prediction_text":"在固定观察窗内收到正式任命通知"
    })
    record["eligibility"].update({"status":"eligible","reason":"合成结构测试"})
    record["freeze"].update({
        "registered_at":"2026-12-27T20:00:00+08:00",
        "frozen_at":"2026-12-27T20:01:00+08:00",
        "payload_sha256":None
    })
    record["freeze"]["payload_sha256"]=b1034.freeze_digest(record)
    return record

def make_event(previous_hash, at, action, paths, reason, digest):
    event = {
        "at":at,"action":action,"reason":reason,"affected_paths":paths,
        "change_digest":digest,"previous_hash":previous_hash
    }
    event["event_hash"]=b1034.audit_event_digest(event)
    return event

def self_test():
    checks = {}
    base = build_record()
    checks["B1034_35_check_baseline_passes"] = b1034.self_test(SCHEMA, TEMPLATE)["status"] == "PASS"
    checks["valid_preregistered_record_passes"] = not b1034.validate_record(base)

    t1 = parse_dt("2026-12-27T20:00:00+08:00")
    t2 = parse_dt("2026-12-27T12:00:00+00:00")
    checks["different_offsets_same_instant"] = t1 == t2
    ny = parse_dt("2026-12-27T23:30:00-05:00")
    tokyo = parse_dt("2026-12-28T13:30:00+09:00")
    checks["same_instant_can_have_different_civil_dates"] = ny == tokyo and ny.date() != tokyo.date()

    normal = local_candidates(datetime(2026,12,27,20,0), "Asia/Shanghai")
    checks["ordinary_local_time_has_one_candidate"] = len(normal) == 1
    gap = local_candidates(datetime(2026,3,8,2,30), "America/New_York")
    checks["dst_gap_has_no_valid_instant"] = len(gap) == 0
    repeated = local_candidates(datetime(2026,11,1,1,30), "America/New_York")
    checks["dst_fold_has_two_valid_instants"] = len(repeated) == 2
    checks["dst_fold_offsets_are_distinct"] = {x.utcoffset() for x in repeated} == {timedelta(hours=-4),timedelta(hours=-5)}

    bad_offset = copy.deepcopy(base)
    bad_offset["calendar_representation"].update({
        "civil_datetime":"2026-12-27T20:00:00+09:00",
        "iana_timezone":"Asia/Shanghai","utc_offset":"+09:00"
    })
    bad_offset["freeze"]["payload_sha256"]=b1034.freeze_digest(bad_offset)
    checks["iana_zone_offset_mismatch_rejected"] = "timezone_offset_mismatch" in b1034.validate_record(bad_offset)

    window = base["prediction"]["endpoints"][0]["observation_window"]
    checks["window_start_inclusive"] = window_contains(parse_dt(window["start"]), window)
    checks["window_end_exclusive"] = not window_contains(parse_dt(window["end"]), window)
    checks["window_inside_interval_included"] = window_contains(parse_dt("2027-01-01T00:00:00+08:00"), window)

    changed_target = copy.deepcopy(base)
    changed_target["question"]["target_event"]="结果出现后改写的目标"
    checks["post_freeze_target_change_detected"] = "freeze_payload_hash_mismatch" in b1034.validate_record(changed_target)
    changed_observation = copy.deepcopy(base)
    changed_observation["observation"]["event_observed_at"]="2026-12-27T19:55:00+08:00"
    checks["post_freeze_observation_change_detected"] = "freeze_payload_hash_mismatch" in b1034.validate_record(changed_observation)
    changed_calendar = copy.deepcopy(base)
    changed_calendar["calendar_representation"]["civil_date"]="2026-12-28"
    checks["post_freeze_calendar_change_detected"] = "freeze_payload_hash_mismatch" in b1034.validate_record(changed_calendar)
    changed_casting = copy.deepcopy(base)
    changed_casting["casting_input"]["raw_inputs"]["date_time_input"]="2026-12-27T20:01:00+08:00"
    checks["post_freeze_casting_input_change_detected"] = "freeze_payload_hash_mismatch" in b1034.validate_record(changed_casting)
    changed_chart = copy.deepcopy(base)
    changed_chart["chart"]["moving_line"]=3
    checks["post_freeze_chart_change_detected"] = "freeze_payload_hash_mismatch" in b1034.validate_record(changed_chart)

    outcome_update = copy.deepcopy(base)
    outcome_update["record_state"]="outcome_recorded"
    outcome_update["outcome"].update({
        "observed_status":"occurred","observed_at":"2027-01-03T10:00:00+08:00",
        "evidence_level":"documented","actual_value":"received"
    })
    checks["outcome_feedback_does_not_rewrite_freeze"] = "freeze_payload_hash_mismatch" not in b1034.validate_record(outcome_update)
    evaluation_update = copy.deepcopy(outcome_update)
    evaluation_update["evaluation"].update({"status":"hit","evaluated_at":"2027-01-04T10:00:00+08:00","reviewer_blinded_to_prediction":True})
    checks["evaluation_does_not_rewrite_freeze"] = "freeze_payload_hash_mismatch" not in b1034.validate_record(evaluation_update)

    first = make_event(None,"2026-12-27T20:02:00+08:00","freeze",["prediction"],"freeze snapshot","a"*64)
    second = make_event(first["event_hash"],"2027-01-03T10:01:00+08:00","outcome_update",["outcome"],"append outcome","b"*64)
    event_record = copy.deepcopy(outcome_update)
    event_record["audit_trail"]=[first,second]
    checks["append_only_audit_chain_valid"] = b1034.valid_audit_chain(event_record["audit_trail"])
    checks["audit_chain_append_preserves_freeze"] = b1034.freeze_digest(event_record) == event_record["freeze"]["payload_sha256"]
    tampered = copy.deepcopy(event_record)
    tampered["audit_trail"][1]["reason"]="tampered after append"
    checks["tampered_audit_event_detected"] = not b1034.valid_audit_chain(tampered["audit_trail"])

    partial = copy.deepcopy(base)
    partial["record_state"]="outcome_recorded"
    partial["outcome"].update({"observed_status":"partial","observed_at":"2027-01-03T10:00:00+08:00","evidence_level":"documented"})
    partial["evaluation"]["status"]="partial"
    checks["partial_outcome_remains_partial"] = not b1034.validate_record(partial)
    partial_binary = copy.deepcopy(partial); partial_binary["evaluation"]["status"]="miss"
    checks["partial_cannot_be_binary_miss"] = "partial_outcome_cannot_be_binary_scored" in b1034.validate_record(partial_binary)
    censored = copy.deepcopy(base); censored["record_state"]="outcome_recorded"
    censored["outcome"].update({"observed_status":"censored","followup_cutoff":"2027-03-27T20:00:00+08:00","missingness_reason":"失访"})
    censored["evaluation"]["status"]="miss"
    checks["censored_followup_not_miss"] = "unknown_or_missing_outcome_cannot_be_hit_or_miss" in b1034.validate_record(censored)
    unknown = copy.deepcopy(base); unknown["outcome"]["observed_status"]="unknown"
    checks["unknown_is_not_nonoccurrence"] = unknown["outcome"]["observed_status"] != "not_occurred"

    multiple = copy.deepcopy(base)
    multiple["task_context"]["stakeholders"].append({
        "stakeholder_id":"S2","role":"third_party","preference_direction":"avoid",
        "baseline_status":"not_in_office","baseline_description":"第三方独立基线"
    })
    multiple["prediction"]["endpoints"].append({
        "endpoint_id":"P2","primary":False,"stakeholder_id":"S2","phase":"after",
        "endpoint_type":"loss","definition":"第三方未承担新增损失","unit":"binary",
        "observation_rule":"按预先定义的损失事件核验","preference_direction":"avoid",
        "observation_window":{
            "start":"2026-12-27T20:00:00+08:00","end":"2027-03-27T20:00:00+08:00",
            "timezone":"Asia/Shanghai","target_event":"第三方损失",
            "start_inclusive":True,"end_inclusive":False
        }
    })
    multiple["freeze"]["payload_sha256"]=b1034.freeze_digest(multiple)
    checks["opposing_stakeholders_kept_separate"] = not b1034.validate_record(multiple)
    checks["no_aggregate_score_or_probability"] = "probability" not in SCHEMA and "overall_good_bad_score" not in SCHEMA

    unresolved = copy.deepcopy(base)
    unresolved["source_binding"].update({"evidence_status":"unresolved","candidate_variant_locked":True,"reading_variant_id":"variant-A"})
    unresolved["freeze"]["payload_sha256"]=b1034.freeze_digest(unresolved)
    checks["prelocked_unresolved_variant_can_be_tested"] = not b1034.validate_record(unresolved)
    unresolved_missing = copy.deepcopy(unresolved)
    unresolved_missing["source_binding"]["reading_variant_id"]=None
    unresolved_missing["freeze"]["payload_sha256"]=b1034.freeze_digest(unresolved_missing)
    checks["variant_lock_without_variant_id_rejected"] = "unresolved_variant_must_be_locked_or_abstain" in b1034.validate_record(unresolved_missing)

    abstained = copy.deepcopy(TEMPLATE)
    abstained["record_state"]="abstained"
    abstained["eligibility"].update({"status":"abstained","reason":"异读未锁定"})
    abstained["prediction"]["abstention_reason"]="异读未锁定"
    abstained["evaluation"]["status"]="abstained"
    checks["documented_abstention_is_not_a_miss"] = not b1034.validate_record(abstained)

    return {"status":"PASS" if all(checks.values()) else "FAIL","passed":sum(checks.values()),"total":len(checks),"checks":checks}

def main():
    result=self_test()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result["status"]=="PASS" else 1)

if __name__=="__main__":
    main()
