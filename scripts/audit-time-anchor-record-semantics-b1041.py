#!/usr/bin/env python3
"""B1041 semantic proposal and backward-compatibility fixtures; no production schema mutation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

A = read("docs/MEIHUA-TIME-ANCHOR-RECORD-SEMANTICS-B1041.json")
T = read("docs/MEIHUA-TIME-ANCHOR-RECORD-SEMANTICS-TESTS-B1041.json")
S = read("docs/PROSPECTIVE-CASE-RECORD-SCHEMA-B1034.json")
P = read("docs/PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json")
E = read("docs/PROSPECTIVE-TIME-ANCHOR-EXTENSION-B1038.json")
B = read("docs/MEIHUA-TIME-ANCHOR-METHOD-CROSSWALK-B1040.json")
checks = {}
def test(name, condition):
    if not condition:
        raise AssertionError(name)
    checks[name] = True

proposal = A["preferred_design"]
selection = proposal["observation_selection"]["shape"]
roles = proposal["time_use_roles"]
house = proposal["house_origin"]
expr = proposal["time_expression_form"]
forecast = proposal["forecast_boundary"]
legacy_anchor_types = E["anchor_types"]
legacy_precision = E["precision_values"]
anchor_def = S["$defs"]["timeAnchor"]["properties"]
endpoint = S["$defs"]["endpoint"]["properties"]
outcome = S["$defs"]["outcome"]["properties"]
observation = S["$defs"]["observation"]["properties"]

test("schema_version_unchanged", E["versioning"]["record_schema_version_unchanged"] == "meihua-prospective-case-record-b1034")
test("schema_has_no_new_proposal_fields", not {"time_use_roles","time_expression_form","house_origin_event_kind"}.intersection(anchor_def))
test("legacy_template_unchanged", "time_anchors" not in P or "observation_selection" not in P["casting_input"])
test("legacy_record_no_migration", A["compatibility"]["old_b1034_records_without_proposed_fields"] == "remain valid; no migration")
test("selected_time_anchor_ids_numeric_only", "实际进入起卦数值映射" in E["semantics"]["selected_time_anchor_ids"])
test("time_use_roles_excludes_numeric_casting", "numeric_casting_input" in roles["excludes"])
test("last_observed_is_distinct_from_last_heard", "末后所闻一句" in A["semantic_findings"][0]["not_equivalent_to"])
test("last_observed_means_actual_observation_endpoint", "实际发生的最后一次观察时点" in A["semantic_findings"][0]["definition"])
test("first_heard_selection_supported", "first_heard" in selection["selection_rule"])
test("last_heard_selection_supported", "last_heard" in selection["selection_rule"])
test("selection_requires_selected_item_reference", any("必须有selected_item_ref" in x for x in A["semantic_findings"][1]["invariants"]))
test("same_timestamp_sequence_order_counterexample", "同一接收/播放时间戳" in A["semantic_findings"][0]["counterexamples"][0])
test("interpretive_calendar_context_role_supported", "interpretive_calendar_context" in roles["allowed_roles"])
test("one_anchor_may_have_multiple_nonexclusive_roles", any("同时进入selected_time_anchor_ids" in x for x in A["semantic_findings"][2]["proposed_shape"]["constraints"]))
test("time_use_roles_uses_object_shape", roles["shape"] == "array<object>")
test("response_horizon_basis_requires_endpoint_id", "endpoint_id" in roles["response_horizon_basis_requires"])
test("multiple_endpoints_are_disambiguated", "P1" in A["semantic_findings"][2]["counterexamples"][0] and "P2" in A["semantic_findings"][2]["counterexamples"][0])
test("observation_selection_is_not_time_use_role", "observation_selection" in roles["excludes"])
test("chronological_stage_boundary_uses_existing_fields", "chronological_stage_boundary" in roles["excludes"] and "chart_frozen_at" in A["semantic_findings"][6]["rules"][0])
test("house_established_or_created_rejected", A["semantic_findings"][3]["decision"] == "reject_compound_label")
test("house_origin_neutral_candidate", house["anchor_type"] == "house_origin")
test("legacy_house_construction_start_preserved", "house_construction_start" in proposal["anchor_type_additions"]["legacy_preserved"] and "house_construction_start" in legacy_anchor_types)
test("house_origin_subtype_not_inferred", "unspecified_by_source" in house["values"] and "仅在来源明确时" in A["semantic_findings"][3]["invariant"])
test("relative_horizon_is_legacy_only", "relative_horizon" in legacy_precision and any("relative_horizon" in x for x in A["semantic_findings"][4]["legacy_handling"]))
test("time_expression_form_separates_expression_type", "time_expression_form" in A["semantic_findings"][4]["candidate"])
test("relative_day_part_supported", "relative_day_part" in expr["values"])
test("relative_duration_supported", "relative_duration" in expr["values"])
test("compound_season_hour_preserves_raw", "冬夕酉时" in A["semantic_findings"][4]["examples"][2]["raw_time_text"])
test("relative_expression_not_normalized_without_anchor", A["semantic_findings"][4]["examples"][0]["normalized_local_datetime"] is None)
test("forecast_window_uses_endpoint_observation_window", forecast["forecast"] == "prediction.endpoints[].observation_window" and "observation_window" in endpoint)
test("actual_occurrence_uses_event_occurrence_target", "event_occurrence" in forecast["actual_event_time"])
test("outcome_observed_at_is_observation_time", "结果被观察/核实的时点" in A["semantic_findings"][5]["rules"][3] and "observed_at" in outcome)
test("followup_cutoff_separate", forecast["followup_cutoff"] == "outcome.followup_cutoff")
test("chart_frozen_at_vs_record_freeze_separate", "chart.chart_frozen_at" in A["semantic_findings"][6]["rules"][0] and "freeze.frozen_at" in A["semantic_findings"][6]["rules"][2])
test("no_default_clock_source", E["design_boundaries"][0].startswith("不选择民用标准时"))
test("sources_are_transcriptions_not_new_original_pages", A["evidence"]["source_limit"].startswith("本批未新增独立实物"))
test("synthetic_only_no_predictive_validation", A["ledger"]["new_predictive_validation"] == 0 and T["data_boundary"]["synthetic_only"] is True)
test("no_production_schema_or_software_change", A["ledger"]["schema_modified"] is False and A["ledger"]["production_software_changed"] is False)
test("planned_check_manifest_matches_script", T["planned_checks"] == list(checks) + ["planned_check_manifest_matches_script","audit_next_is_bounded"])
test("audit_next_is_bounded", A["next"].startswith("B1042") and len(A["next"]) < 400)

print(json.dumps({"status":"PASS","passed":len(checks),"total":40,"checks":checks},ensure_ascii=False,indent=2))
