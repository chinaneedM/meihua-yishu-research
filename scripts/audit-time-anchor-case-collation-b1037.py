#!/usr/bin/env python3
"""B1037: validate historical time-anchor distinctions; no divination or scoring."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "MEIHUA-TIME-ANCHOR-CASE-COLLATION-B1037.json"
PROPOSAL = ROOT / "docs" / "PROSPECTIVE-TIME-ANCHOR-FIELD-PROPOSAL-B1037.json"

def main():
    a = json.loads(AUDIT.read_text(encoding="utf-8"))
    p = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    cases = {x["id"]: x for x in a["case_matrix"]}
    checks = {}
    checks["all_twelve_case_rows_present"] = len(cases) == 12
    checks["plum_has_ndl_kyushu_date"] = cases["C01_PLUM"]["narrative_time"] == "辰年十二月十七日申时"
    checks["plum_keio_date_not_filled"] = "未见" in cases["C01_PLUM"]["keio_date_status"]
    checks["plum_not_three_complete_date_witnesses"] = "不能形成三见证日期互证" in cases["C01_PLUM"]["confidence"]
    checks["peony_has_three_witnesses"] = all(k in cases["C02_PEONY"]["locations"] for k in ("ndl","kyushu","keio"))
    checks["peony_response_separate_from_input"] = "明日午时" in cases["C02_PEONY"]["target_and_response"] and "卯时" in cases["C02_PEONY"]["narrative_time_variants"][0]
    checks["night_knock_no_numeric_month"] = "数字月份" in cases["C03_NIGHT_KNOCK"]["calendar_precision"]
    checks["night_knock_sound_and_hour_separate"] = cases["C03_NIGHT_KNOCK"]["casting_input"]["sound_counts"] == [1,5] and cases["C03_NIGHT_KNOCK"]["casting_input"]["hour_number"] == 10
    checks["today_word_not_calendar_input"] = "不把“日”字解析为历日输入" in cases["C04_TODAY_MOTION"]["temporal_classification"]
    checks["animal_birth_and_purchase_separate"] = cases["C05_ANIMAL_BIRTH"]["anchor"] != cases["C06_ANIMAL_PURCHASE"]["anchor"]
    checks["birth_has_hour_precision"] = cases["C05_ANIMAL_BIRTH"]["precision"] == "年月日时四层明示"
    checks["purchase_hour_not_imputed"] = "未明写时" in cases["C06_ANIMAL_PURCHASE"]["precision"]
    checks["house_and_tree_origins_separate"] = cases["C07_HOUSE_CONSTRUCTION"]["anchor"] != cases["C08_TREE_PLANTING"]["anchor"]
    checks["utensil_wording_unresolved"] = "仍待校" in cases["C09_UTENSIL_COMPLETION"]["precision"]
    checks["ox_call_not_birth_anchor"] = "不是牛出生" in cases["C10_OX_CALL"]["temporal_classification"]
    checks["chicken_call_not_birth_anchor"] = "不是鸡初生" in cases["C11_CHICKEN_CALL"]["temporal_classification"]
    checks["dead_branch_not_planting_anchor"] = "不是树木初植" in cases["C12_DEAD_BRANCH"]["temporal_classification"]
    checks["no_new_page_coverage"] = a["ledger"]["new_page_coverage"] == 0
    checks["no_new_independent_lineage"] = a["ledger"]["new_independent_lineages"] == 0
    checks["no_predictive_validation"] = a["ledger"]["new_predictive_validation"] == 0
    checks["proposal_is_not_implemented"] = p["status"] == "proposal_only_not_implemented"
    checks["proposal_uses_anchor_array"] = p["top_level_field"]["name"] == "time_anchors"
    checks["casting_input_links_selected_anchors"] = p["casting_input_field"]["name"] == "selected_time_anchor_ids"
    checks["proposal_keeps_old_records_compatible"] = "B1034旧记录不迁移仍可读取" in p["compatibility"]
    checks["no_default_clock_source"] = len(p["not_decided"]) >= 5
    checks["all_page_sha256_values_well_formed"] = all(
        len(v) == 64 and all(ch in "0123456789abcdef" for ch in v)
        for group in (a["evidence"]["keio"]["inherited_image_checksums"],
                      a["evidence"]["ndl"]["selected_image_checksums"],
                      a["evidence"]["kyushu"]["selected_image_checksums"])
        for v in group.values()
    )
    passed = sum(checks.values())
    result = {"status":"PASS" if passed == len(checks) else "FAIL","passed":passed,"total":len(checks),"checks":checks}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    raise SystemExit(main())
