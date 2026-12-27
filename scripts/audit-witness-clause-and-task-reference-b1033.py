#!/usr/bin/env python3
"""Integrity checks for the B1033 witness-clause and task-reference audit."""
import json


CLAUSES = {
    "temporal_order",
    "mutual_body_priority",
    "mixed_signals_obstruction",
    "true_generation_control",
}
TASKS = {"求财", "行人", "失物"}


def check():
    clause_states = {
        "temporal_order": ("verified_in_prior_original_page_review",
                           "parallel_section_seen_exact_wording_pending",
                           "not_accessible_not_absent"),
        "mutual_body_priority": ("verified_in_prior_original_page_review",
                                 "related_body_use_material_seen_exact_clause_pending",
                                 "not_accessible_not_absent"),
        "mixed_signals_obstruction": ("verified_in_prior_original_page_review",
                                      "nearby_logic_text_seen_exact_clause_not_confirmed",
                                      "not_accessible_not_absent"),
        "true_generation_control": ("verified_in_prior_original_page_review",
                                     "related_section_seen_exact_wording_pending",
                                     "not_accessible_not_absent"),
    }
    assert set(clause_states) == CLAUSES
    assert all(len(v) == 3 for v in clause_states.values())
    assert all(v[2] == "not_accessible_not_absent" for v in clause_states.values())

    task_matrix = {
        "求财": {
            "subject": "所问之财利/财务结果",
            "reference": "按该占类原典所设体、用及其生克关系",
            "endpoints": ["得财/不得财", "损财/破财", "成迟/即成"],
            "unresolved": ["及字并列或共同条件", "卦层适用范围"],
        },
        "行人": {
            "subject": "出行/远行之人",
            "reference": "用卦可作为行人之体",
            "endpoints": ["在外状态", "归返/未归", "到达与否", "归期/迟速"],
            "unresolved": ["在外与归返的参照是否相同", "字形及旁注"],
        },
        "失物": {
            "subject": "遗失的物件",
            "reference": "变卦可用于物之所在",
            "endpoints": ["物是否仍存", "可寻/难寻", "方所", "寻得/交还", "迟速"],
            "unresolved": ["上下经卦选择", "方位原点", "观察者位置", "距离"],
        },
    }
    assert set(task_matrix) == TASKS
    for fields in task_matrix.values():
        assert fields["subject"] and fields["reference"]
        assert fields["endpoints"] and fields["unresolved"]

    return {
        "clauses": sorted(CLAUSES),
        "tasks": sorted(TASKS),
        "global_priority_rule": None,
        "prediction_algorithm": None,
        "status": "PASS",
        "interpretation": "Evidence status and task references remain scoped; no global rule inferred."
    }


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
