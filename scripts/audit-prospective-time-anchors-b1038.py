#!/usr/bin/env python3
"""B1038 synthetic compatibility tests for the optional multi-time-anchor record extension."""
from __future__ import annotations
import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json"
TEMPLATE_PATH = ROOT / "docs" / "PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json"
VALIDATOR_PATH = ROOT / "scripts" / "audit-learning-name-endpoints-b1034.py"
TESTS_PATH = ROOT / "docs" / "PROSPECTIVE-TIME-ANCHOR-TESTS-B1038.json"
AUDIT_PATH = ROOT / "docs" / "PROSPECTIVE-TIME-ANCHOR-COMPATIBILITY-AUDIT-B1038.json"

spec = importlib.util.spec_from_file_location("b1034_validator_b1038", VALIDATOR_PATH)
b1034 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1034)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
TEMPLATE = json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))

def anchor(anchor_id, anchor_type, raw, precision, role, evidence="documented",
           normalized=None, calendar="unknown", zone=None, offset=None, fold=None, source="synthetic:B1038"):
    return {
        "anchor_id":anchor_id,
        "anchor_type":anchor_type,
        "raw_time_text":raw,
        "normalized_local_datetime":normalized,
        "precision":precision,
        "calendar_basis":calendar,
        "reference_role":role,
        "iana_timezone":zone,
        "utc_offset":offset,
        "dst_fold":fold,
        "evidence_status":evidence,
        "source_ref":source
    }

def synthetic_record(record_id, method="mixed", anchors=None, selected=None, mapping="fixture-v1"):
    record = copy.deepcopy(TEMPLATE)
    record.update({
        "record_id":record_id,
        "study_mode":"synthetic",
        "record_state":"not_testable",
        "consent_status":"synthetic_only"
    })
    record["eligibility"].update({"status":"not_testable","reason":"B1038 synthetic structure fixture only"})
    record["outcome"]["evidence_level"] = "synthetic"
    record["casting_input"].update({
        "method":method,
        "method_version":"b1038-fixture-v1",
        "time_input_policy":"other",
        "mapping_policy_id":mapping
    })
    record["casting_input"]["raw_inputs"]["date_time_input"] = None
    record["time_anchors"] = copy.deepcopy(anchors if anchors is not None else [])
    record["casting_input"]["selected_time_anchor_ids"] = list(selected if selected is not None else [])
    return record

def registered_record():
    record = copy.deepcopy(TEMPLATE)
    record.update({
        "record_id":"MH-OBS-B1038-REGISTERED-0001",
        "record_state":"pre_registered",
        "study_mode":"prospective",
        "consent_status":"opt_in"
    })
    record["task_context"].update({
        "task":"求名","task_subtype":"position_attainment","querent_role":"self","target_role":"seeker",
        "baseline_status":"seeking_position","baseline_description":"登记时尚未取得目标职位",
        "preference_direction":"seek","primary_stakeholder_id":"S1",
        "stakeholders":[{
            "stakeholder_id":"S1","role":"querent","preference_direction":"seek",
            "baseline_status":"seeking_position","baseline_description":"尚未取得职位"
        }]
    })
    record["question"].update({
        "anonymized_summary":"合成测试：求问目标职位是否获得正式任命",
        "target_event":"收到指定职位的正式任命通知",
        "success_definition":"固定观察窗内收到正式书面任命"
    })
    record["observation"].update({
        "source_type":"direct","observer_role":"querent",
        "event_observed_at":"2026-12-27T19:50:00+08:00",
        "first_observed_at":"2026-12-27T19:50:00+08:00",
        "recorded_at":"2026-12-27T19:51:00+08:00",
        "temporal_relation_to_casting":"before_question",
        "event_category":"ordinary_event","redacted_description":"仅供B1038合成测试"
    })
    record["calendar_representation"].update({
        "civil_datetime":"2026-12-27T20:00:00+08:00",
        "iana_timezone":"Asia/Shanghai","utc_offset":"+08:00","dst_status":"no",
        "calendar_system":"gregorian","civil_date":"2026-12-27","calendar_source":"synthetic:B1038",
        "day_boundary_policy":"civil_midnight","reference_person":"querent",
        "location_precision":"unknown","dst_fold":None,"timezone_database_version":"system-tzdb"
    })
    record["casting_input"].update({
        "method":"date_time","method_version":"b1038-fixture-v1",
        "time_input_policy":"civil_clock","mapping_policy_id":"fixture-date-time-v1"
    })
    record["casting_input"]["raw_inputs"]["date_time_input"] = "2026-12-27T20:00:00+08:00"
    record["chart"].update({
        "main_hexagram":"合成测试卦","body_trigram":"乾","use_trigram":"坤","moving_line":2,
        "mutual_body_trigram":"兑","mutual_use_trigram":"艮","changed_hexagram":"合成测试变卦",
        "calculation_trace":"synthetic-only","chart_frozen_at":"2026-12-27T20:00:10+08:00"
    })
    record["source_binding"].update({
        "source_id":"MH-S-0036","witness_id":"synthetic-witness","audit_id":"B1038",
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
    record["time_anchors"] = [anchor(
        "cast-start","casting_started","2026-12-27T20:00","minute","querent",
        normalized="2026-12-27T20:00",calendar="gregorian_civil",
        zone="Asia/Shanghai",offset="+08:00",source="synthetic:B1038:registered"
    )]
    record["casting_input"]["selected_time_anchor_ids"] = ["cast-start"]
    record["freeze"]["payload_sha256"] = b1034.freeze_digest(record)
    return record

def has_error(record, code):
    return code in b1034.validate_record(record)

def valid(record):
    return not b1034.validate_record(record)

def main():
    checks = {}
    schema_casting = SCHEMA["$defs"]["castingInput"]
    anchor_schema = SCHEMA["$defs"]["timeAnchor"]
    normalized_schema = anchor_schema["properties"]["normalized_local_datetime"]

    checks["schema_optional_time_anchors"] = "time_anchors" in SCHEMA["properties"] and "time_anchors" not in SCHEMA["required"]
    checks["schema_optional_selected_ids"] = "selected_time_anchor_ids" in schema_casting["properties"] and "selected_time_anchor_ids" not in schema_casting["required"]
    checks["schema_anchor_required_fields"] = set(anchor_schema["required"]) == {"anchor_id","anchor_type","raw_time_text","precision","reference_role","evidence_status"}
    checks["schema_cross_field_pairing"] = len(SCHEMA.get("allOf", [])) >= 2
    checks["schema_partial_local_not_rfc3339"] = "format" not in normalized_schema and "不带Z或UTC偏移" in normalized_schema.get("description", "")

    checks["legacy_template_no_migration"] = "time_anchors" not in TEMPLATE and "selected_time_anchor_ids" not in TEMPLATE["casting_input"]
    checks["template_valid_without_extension"] = valid(TEMPLATE)
    empty = synthetic_record("MH-OBS-B1038-EMPTY-0001", method="sound", anchors=[], selected=[])
    checks["empty_extension_arrays_pass"] = valid(empty)

    cast_anchor = anchor(
        "cast-start","casting_started","2026-12-27T20:00","minute","querent",
        normalized="2026-12-27T20:00",calendar="gregorian_civil",
        zone="Asia/Shanghai",offset="+08:00",source="synthetic:B1038:cast"
    )
    selected_record = synthetic_record("MH-OBS-B1038-SELECTED-0001", method="date_time", anchors=[cast_anchor], selected=["cast-start"], mapping="date-time-map-v1")
    checks["selected_anchor_record_pass"] = valid(selected_record)

    birth = anchor("birth","object_birth","动物初生：2026-06-01辰时","hour","object",
                   normalized="2026-06-01T08",calendar="gregorian_civil",source="synthetic:B1038:birth")
    purchase = anchor("purchase","object_purchase","初次置买：2026-06-02","day","object",
                      normalized="2026-06-02",calendar="gregorian_civil",source="synthetic:B1038:purchase")
    animal = synthetic_record("MH-OBS-B1038-ANIMAL-0001",method="object",anchors=[birth,purchase],selected=["birth"],mapping="object-origin-v1")
    checks["animal_birth_purchase_separate"] = valid(animal) and birth["anchor_type"] != purchase["anchor_type"] and birth["precision"] == "hour" and purchase["precision"] == "day" and animal["casting_input"]["selected_time_anchor_ids"] == ["birth"]

    house = anchor("house-start","house_construction_start","房屋初创：2026-01-10","day","object",normalized="2026-01-10",calendar="gregorian_civil")
    tree = anchor("tree-plant","tree_planting","树木初植：2026-02-11","day","object",normalized="2026-02-11",calendar="gregorian_civil")
    utensil = anchor("utensil-place","object_completed_or_placed","置成器物","unknown","object",calendar="unknown")
    objects = synthetic_record("MH-OBS-B1038-OBJECTS-0001",method="object",anchors=[house,tree,utensil],selected=["house-start"],mapping="object-origin-v1")
    checks["object_origins_separate"] = valid(objects) and len({x["anchor_type"] for x in objects["time_anchors"]}) == 3

    occurrence = anchor("sound-event","event_occurrence","声音实际发生","unknown","event_location",evidence="documented")
    heard = anchor("sound-heard","first_observed","占者首次听见","unknown","observer",evidence="documented")
    sound = synthetic_record("MH-OBS-B1038-SOUND-0001",method="sound",anchors=[occurrence,heard],selected=[],mapping="sound-count-v1")
    checks["sound_event_observation_separate"] = valid(sound) and occurrence["anchor_type"] != heard["anchor_type"] and sound["casting_input"]["selected_time_anchor_ids"] == []

    sent = anchor("message-sent","message_sent","消息发送时刻","minute","sender",normalized="2026-12-27T10:00",calendar="gregorian_civil")
    received = anchor("message-received","message_received","消息接收时刻","minute","receiver",normalized="2026-12-27T18:00",calendar="gregorian_civil")
    remote = synthetic_record("MH-OBS-B1038-REMOTE-0001",method="mixed",anchors=[sent,received],selected=[],mapping="remote-message-context-v1")
    checks["remote_send_receive_separate"] = valid(remote) and sent["reference_role"] == "sender" and received["reference_role"] == "receiver"

    plum_trigger = anchor("plum-trigger","event_occurrence","雀争枝坠地","unknown","event_location",evidence="inherited_original_page",source="B1037:C01_PLUM")
    plum_cast = anchor("plum-cast","casting_started","辰年十二月十七日申时","hour","querent",calendar="other",evidence="inherited_original_page",source="B1037:C01_PLUM:NDL-N11R3")
    plum_target = anchor("plum-target","target_event","明日晚女子折花伤股","relative_horizon","target",calendar="unknown",evidence="inherited_original_page",source="B1037:C01_PLUM")
    plum = synthetic_record("MH-OBS-B1038-PLUM-0001",method="mixed",anchors=[plum_trigger,plum_cast,plum_target],selected=["plum-cast"],mapping="historical-plum-example-v1")
    checks["plum_trigger_cast_target_separate"] = valid(plum) and plum["casting_input"]["selected_time_anchor_ids"] == ["plum-cast"] and plum_target["anchor_type"] not in {"casting_started","event_occurrence"}

    peony_question = anchor("peony-question","question_formed","客问牡丹花盛是否有数","unknown","querent",evidence="inherited_original_page",source="B1037:C02_PEONY")
    peony_cast = anchor("peony-cast","casting_started","巳年三月十六日卯时","hour","querent",calendar="other",evidence="inherited_original_page",source="B1037:C02_PEONY")
    peony_target = anchor("peony-target","target_event","明日午时马践花","relative_horizon","target",calendar="unknown",evidence="inherited_original_page",source="B1037:C02_PEONY")
    peony = synthetic_record("MH-OBS-B1038-PEONY-0001",method="mixed",anchors=[peony_question,peony_cast,peony_target],selected=["peony-cast"],mapping="historical-peony-example-v1")
    checks["peony_question_cast_response_separate"] = valid(peony) and peony["casting_input"]["selected_time_anchor_ids"] == ["peony-cast"]

    winter = anchor("winter-evening","event_occurrence","冬夕酉时","season_and_hour","event_location",calendar="seasonal_phrase",evidence="inherited_original_page",source="B1037:C03_NIGHT_KNOCK")
    winter_record = synthetic_record("MH-OBS-B1038-WINTER-0001",anchors=[winter],selected=[])
    checks["season_hour_raw_preserved"] = valid(winter_record) and winter["normalized_local_datetime"] is None and winter["raw_time_text"] == "冬夕酉时"

    horizon = anchor("response-horizon","target_event","明日午时","relative_horizon","target",calendar="unknown",evidence="inherited_original_page",source="B1037:C02_PEONY")
    horizon_record = synthetic_record("MH-OBS-B1038-HORIZON-0001",anchors=[horizon],selected=[])
    checks["relative_horizon_raw_preserved"] = valid(horizon_record) and horizon["normalized_local_datetime"] is None

    missing_selection = synthetic_record("MH-OBS-B1038-MISSING-SELECTION-0001",anchors=[cast_anchor],selected=["cast-start"])
    del missing_selection["casting_input"]["selected_time_anchor_ids"]
    checks["missing_selection_rejected"] = has_error(missing_selection,"selected_time_anchor_ids_required_when_time_anchors_present")

    missing_anchors = synthetic_record("MH-OBS-B1038-MISSING-ANCHORS-0001",anchors=[cast_anchor],selected=["cast-start"])
    del missing_anchors["time_anchors"]
    checks["missing_anchors_rejected"] = has_error(missing_anchors,"time_anchors_required_when_selected_ids_present")

    unknown_selected = synthetic_record("MH-OBS-B1038-UNKNOWN-SELECTED-0001",anchors=[cast_anchor],selected=["not-present"])
    checks["unknown_selected_id_rejected"] = has_error(unknown_selected,"selected_time_anchor_id_not_found")

    duplicate_anchor = synthetic_record("MH-OBS-B1038-DUP-ANCHOR-0001",anchors=[cast_anchor,copy.deepcopy(cast_anchor)],selected=["cast-start"])
    checks["duplicate_anchor_id_rejected"] = has_error(duplicate_anchor,"duplicate_time_anchor_id")

    duplicate_selected = synthetic_record("MH-OBS-B1038-DUP-SELECTED-0001",anchors=[cast_anchor],selected=["cast-start","cast-start"])
    checks["duplicate_selected_id_rejected"] = has_error(duplicate_selected,"duplicate_selected_time_anchor_id")

    target_selected = synthetic_record("MH-OBS-B1038-TARGET-SELECTED-0001",anchors=[plum_target],selected=["plum-target"])
    checks["target_event_not_selectable"] = has_error(target_selected,"non_input_time_anchor_selected")

    known = anchor("known","result_first_known","首次知悉结果","minute","record_keeper",normalized="2026-12-28T10:00",calendar="gregorian_civil")
    known_selected = synthetic_record("MH-OBS-B1038-KNOWN-SELECTED-0001",anchors=[known],selected=["known"])
    checks["result_first_known_not_selectable"] = has_error(known_selected,"non_input_time_anchor_selected")

    recorded = anchor("recorded","recorded","记录时间","minute","record_keeper",normalized="2026-12-28T10:00",calendar="gregorian_civil")
    recorded_selected = synthetic_record("MH-OBS-B1038-RECORDED-SELECTED-0001",anchors=[recorded],selected=["recorded"])
    checks["recorded_not_selectable"] = has_error(recorded_selected,"non_input_time_anchor_selected")

    date_time_empty = synthetic_record("MH-OBS-B1038-DATETIME-EMPTY-0001",method="date_time",anchors=[cast_anchor],selected=[])
    checks["date_time_method_requires_selection"] = has_error(date_time_empty,"date_time_method_requires_selected_time_anchor")

    no_policy = synthetic_record("MH-OBS-B1038-NO-POLICY-0001",anchors=[cast_anchor],selected=["cast-start"],mapping=None)
    checks["selected_requires_mapping_policy"] = has_error(no_policy,"selected_time_anchors_require_mapping_policy_id")

    bad_precision = anchor("bad-precision","casting_started","时间","minute-ish","querent")
    checks["invalid_precision_rejected"] = has_error(synthetic_record("MH-OBS-B1038-BAD-PRECISION-0001",anchors=[bad_precision]),"invalid_time_anchor_precision")

    precision_mismatch = anchor("precision-mismatch","casting_started","2026-12-27","day","querent",normalized="2026-12-27T20:00",calendar="gregorian_civil")
    checks["normalized_precision_mismatch_rejected"] = has_error(synthetic_record("MH-OBS-B1038-PRECISION-MISMATCH-0001",anchors=[precision_mismatch]),"time_anchor_normalized_precision_mismatch")

    invalid_date = anchor("invalid-date","casting_started","2026-02-30","day","querent",normalized="2026-02-30",calendar="gregorian_civil")
    checks["invalid_gregorian_date_rejected"] = has_error(synthetic_record("MH-OBS-B1038-INVALID-DATE-0001",anchors=[invalid_date]),"time_anchor_normalized_datetime_invalid")

    no_basis = anchor("no-basis","casting_started","2026-12-27","day","querent",normalized="2026-12-27",calendar=None)
    checks["normalized_requires_calendar_basis"] = has_error(synthetic_record("MH-OBS-B1038-NO-BASIS-0001",anchors=[no_basis]),"time_anchor_normalized_requires_calendar_basis")

    raw_other = anchor("raw-other","casting_started","己巳年三月十六日卯时","hour","querent",normalized="2026-04-01T06",calendar="other")
    checks["raw_basis_with_gregorian_normalization_passes"] = valid(synthetic_record("MH-OBS-B1038-RAW-BASIS-0001",anchors=[raw_other],selected=["raw-other"]))
    checks["local_wall_time_has_no_offset_suffix"] = "+" not in cast_anchor["normalized_local_datetime"] and not cast_anchor["normalized_local_datetime"].endswith("Z") and valid(selected_record)

    bad_offset = anchor("bad-offset","casting_started","2026-12-27T20:00","minute","querent",normalized="2026-12-27T20:00",calendar="gregorian_civil",offset="+25:99")
    checks["invalid_utc_offset_rejected"] = has_error(synthetic_record("MH-OBS-B1038-BAD-OFFSET-0001",anchors=[bad_offset]),"invalid_time_anchor_utc_offset")

    date_offset = anchor("date-offset","object_birth","2026-12-27","day","object",normalized="2026-12-27",calendar="gregorian_civil",offset="+08:00")
    checks["offset_requires_time_precision"] = has_error(synthetic_record("MH-OBS-B1038-DATE-OFFSET-0001",anchors=[date_offset]),"time_anchor_utc_offset_requires_time_precision")

    fold_no_zone = anchor("fold-no-zone","casting_started","2026-11-01T01:30","minute","querent",normalized="2026-11-01T01:30",calendar="gregorian_civil",fold=0)
    checks["dst_fold_requires_zone_and_time"] = has_error(synthetic_record("MH-OBS-B1038-FOLD-NO-ZONE-0001",anchors=[fold_no_zone]),"time_anchor_dst_fold_requires_iana_timezone_and_time")

    unknown_zone = anchor("unknown-zone","casting_started","2026-12-27T20:00","minute","querent",normalized="2026-12-27T20:00",calendar="gregorian_civil",zone="Mars/NoSuchZone")
    checks["unknown_iana_zone_rejected"] = has_error(synthetic_record("MH-OBS-B1038-UNKNOWN-ZONE-0001",anchors=[unknown_zone]),"unknown_time_anchor_iana_timezone")

    gap = anchor("dst-gap","casting_started","2026-03-08T02:30","minute","querent",normalized="2026-03-08T02:30",calendar="gregorian_civil",zone="America/New_York",offset="-05:00")
    checks["dst_gap_rejected"] = has_error(synthetic_record("MH-OBS-B1038-DST-GAP-0001",anchors=[gap]),"time_anchor_nonexistent_local_datetime")

    fold_missing = anchor("dst-fold","casting_started","2026-11-01T01:30","minute","querent",normalized="2026-11-01T01:30",calendar="gregorian_civil",zone="America/New_York")
    checks["dst_fold_choice_required"] = has_error(synthetic_record("MH-OBS-B1038-DST-FOLD-MISSING-0001",anchors=[fold_missing]),"time_anchor_ambiguous_local_datetime_requires_fold")

    fold0 = anchor("dst-fold0","casting_started","2026-11-01T01:30","minute","querent",normalized="2026-11-01T01:30",calendar="gregorian_civil",zone="America/New_York",offset="-04:00",fold=0)
    checks["dst_fold0_passes"] = valid(synthetic_record("MH-OBS-B1038-DST-FOLD0-0001",anchors=[fold0]))

    fold1 = anchor("dst-fold1","casting_started","2026-11-01T01:30","minute","querent",normalized="2026-11-01T01:30",calendar="gregorian_civil",zone="America/New_York",offset="-05:00",fold=1)
    checks["dst_fold1_passes"] = valid(synthetic_record("MH-OBS-B1038-DST-FOLD1-0001",anchors=[fold1]))

    mismatch = anchor("zone-offset-mismatch","casting_started","2026-12-27T20:00","minute","querent",normalized="2026-12-27T20:00",calendar="gregorian_civil",zone="Asia/Shanghai",offset="+09:00")
    checks["zone_offset_mismatch_rejected"] = has_error(synthetic_record("MH-OBS-B1038-ZONE-MISMATCH-0001",anchors=[mismatch]),"time_anchor_timezone_offset_mismatch")

    registered = registered_record()
    changed = copy.deepcopy(registered)
    changed["time_anchors"][0]["raw_time_text"] = "2026-12-27T20:01"
    checks["frozen_anchor_mutation_detected"] = valid(registered) and has_error(changed,"freeze_payload_hash_mismatch")

    checks["no_default_clock_source"] = "default" not in anchor_schema and "default" not in schema_casting["properties"]["selected_time_anchor_ids"] and set(schema_casting["properties"]["time_input_policy"]["enum"]) == {"civil_clock","local_mean_solar","apparent_solar","remote_target_clock","other","unknown"}

    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    checks["synthetic_only_no_predictive_validation"] = audit["ledger"]["synthetic_tests"] == 46 and audit["ledger"]["real_case_data_collected"] is False and audit["ledger"]["new_predictive_validation"] == 0 and audit["ledger"]["production_software_changed"] is False

    test_manifest = json.loads(TESTS_PATH.read_text(encoding="utf-8"))
    planned = set(test_manifest["planned_checks"])
    checks["planned_check_manifest_matches_script"] = planned == (set(checks) | {"planned_check_manifest_matches_script"}) and test_manifest["expected_total"] == len(planned)

    passed = sum(bool(value) for value in checks.values())
    result = {"status":"PASS" if passed == len(checks) else "FAIL","passed":passed,"total":len(checks),"checks":checks}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
