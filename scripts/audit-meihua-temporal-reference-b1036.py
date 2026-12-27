#!/usr/bin/env python3
"""B1036 structural audit for the Meihua temporal-reference matrix."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "MEIHUA-TEMPORAL-REFERENCE-AND-INPUT-MAPPING-B1036.json"
REPORT = ROOT / "docs" / "batches" / "B1036-MEIHUA-TEMPORAL-REFERENCE-AND-INPUT-MAPPING.md"

def main():
    data = json.loads(AUDIT.read_text(encoding="utf-8"))
    checks = {}
    pages = data["evidence"]["page_images"]
    methods = data["method_matrix"]
    roles = data["temporal_roles"]
    candidates = data["competing_time_reference_models"]
    checks["batch_id"] = data["batch"] == "B1036"
    checks["existing_1925_witness"] = data["evidence"]["existing_witness"]["source_id"] == "MH-S-0004"
    checks["publication_date_not_creation_date"] = data["evidence"]["existing_witness"]["publication_date"] == "1925-11"
    checks["twelve_new_page_images"] = len(pages) == 12
    checks["page_indices_unique"] = len({p["pdf_index"] for p in pages}) == 12
    checks["page_receipts_present"] = all(p.get("receipt") and p.get("scope") for p in pages)
    checks["no_new_physical_item_claim"] = data["ledger"]["new_physical_items"] == 0
    checks["no_new_source_claim"] = data["ledger"]["new_sources"] == 0
    checks["no_new_lineage_claim"] = data["ledger"]["new_independent_textual_lineages"] == 0
    checks["no_prediction_validation_claim"] = data["ledger"]["new_predictive_validation"] == 0
    checks["method_matrix_nineteen"] = len(methods) == 19
    checks["method_ids_unique"] = len({m["id"] for m in methods}) == len(methods)
    checks["all_methods_have_limits"] = all(m.get("not_infer") for m in methods)
    checks["temporal_roles_eleven"] = len(roles) == 11
    checks["temporal_role_ids_unique"] = len({r["id"] for r in roles}) == len(roles)
    checks["clock_candidates_nine"] = len(candidates) == 9
    checks["no_clock_candidate_selected"] = all(c["status"] != "selected" for c in candidates)
    checks["static_cast_and_static_object_separate"] = (
        any(m["id"] == "M13" and m["method"] == "静占" for m in methods)
        and any(m["id"] == "M09" and m["method"] == "静物占" for m in methods)
    )
    checks["刻应_and_克应_separate"] = (
        "刻应" in data["temporal_semantics"]["ke_ying_vs_ke_ying_characters"]
        and "克应" in data["temporal_semantics"]["ke_ying_vs_ke_ying_characters"]
    )
    checks["wanwufu_competing_readings_three"] = all(
        key in data["temporal_semantics"]["wanwu_fu"]
        for key in ("reading_A", "reading_B", "reading_C")
    )
    checks["wanwufu_has_cross_checks"] = len(data["temporal_semantics"]["wanwu_fu"]["cross_checks"]) >= 3
    checks["transcription_discrepancy_logged"] = (
        len(data["transcription_discrepancies"]) == 1
        and "方应" in data["transcription_discrepancies"][0]["topic"]
        and "方应" in data["transcription_discrepancies"][0]["original_image"]["reading"]
        and "方应" in data["transcription_discrepancies"][0]["modern_transcription"]["reading"]
    )
    checks["response_horizons_separate"] = len(data["response_time_models"]) == 5
    checks["schema_change_deferred"] = "本轮不修改Schema" in data["schema_gap"]["status"]
    checks["p0_questions_remain_open"] = data["baseline"]["p0_open"] == [
        "MH-Q-0001", "MH-Q-0064", "MH-Q-0065", "MH-Q-0066"
    ]
    checks["report_exists"] = REPORT.exists()
    result = {"status": "PASS" if all(checks.values()) else "FAIL",
              "passed": sum(checks.values()), "total": len(checks), "checks": checks}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)

if __name__ == "__main__":
    main()
