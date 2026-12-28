"""Check the B1037/B1040 input projection and B1041 vocabulary using B1042."""
import argparse
from collections import Counter
from copy import deepcopy
import json

from time_anchor_candidate_b1042 import EXTRA_TYPES, FRAGMENT, ROOT, BASE, inspect_record


def load(name):
    return json.loads((ROOT / "docs" / name).read_bytes())


TEMPLATE = load("PROSPECTIVE-CASE-RECORD-TEMPLATE-B1034.json")
ROWS = load("MEIHUA-TIME-ANCHOR-PROJECTIONS-B1042.json")["rows"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def project(row):
    """Materialize only a synthetic, non-scorable input projection. No exact date invented."""
    record = deepcopy(TEMPLATE)
    case = row["id"]
    record.update(record_id="MH-OBS-B1042-" + case.replace("_", "-"), study_mode="synthetic",
                  record_state="not_testable", consent_status="synthetic_only", time_anchors=[])
    record["eligibility"].update(status="not_testable", reason="只核时间输入，缺独立的事前登记与随访")
    record["outcome"]["evidence_level"] = "synthetic"
    if row["forecast"]:
        record["prediction"]["prediction_text"] = " / ".join(
            f"{witness} {text}" for witness, text in row["forecast"].items())
    casting = record["casting_input"]
    casting.update(method=row["method"], method_version="B1042-projection",
                   selected_time_anchor_ids=[], mapping_policy_id=None)
    if row["input"] is not None:
        anchor = {
            "anchor_id": "input", "anchor_type": row["anchor_type"], "raw_time_text": row["input"],
            "precision": row["precision"], "time_expression_form": row["form"],
            "normalized_local_datetime": None, "calendar_basis": "unknown",
            "reference_role": "object" if row["method"] == "object" else "unknown",
            "evidence_status": "inferred", "source_ref": "synthetic:B1042:B1040:" + case
        }
        if "house_origin_event_kind" in row:
            anchor["house_origin_event_kind"] = row["house_origin_event_kind"]
        record["time_anchors"].append(anchor)
        casting.update(selected_time_anchor_ids=["input"], mapping_policy_id="B1040:" + case)
    return record


def check_vocabulary():
    proposal = load("MEIHUA-TIME-ANCHOR-RECORD-SEMANTICS-B1041.json")["preferred_design"]
    defs = FRAGMENT["$defs"]
    fields = defs["anchorExtension"]["properties"]
    require(set(proposal["anchor_type_additions"]["conditional"]) == EXTRA_TYPES, "new type drift")
    for key in ("selection_rule", "selection_basis"):
        require(defs["observationSelection"]["properties"][key]["enum"] ==
                proposal["observation_selection"]["shape"][key], key)
    require(fields["house_origin_event_kind"]["enum"] == proposal["house_origin"]["values"], "house kinds")
    require(fields["time_expression_form"]["enum"] == proposal["time_expression_form"]["values"], "forms")
    roles = defs["timeUseRole"]["oneOf"]
    require([r["properties"]["role"]["const"] for r in roles] == proposal["time_use_roles"]["allowed_roles"],
            "role vocabulary")
    require(roles[1]["properties"]["endpoint_id"] == BASE["$defs"]["endpoint"]["properties"]["endpoint_id"],
            "endpoint ID shape drift")


def audit():
    check_vocabulary()
    prior = load("MEIHUA-TIME-ANCHOR-METHOD-CROSSWALK-B1040.json")["case_crosswalk"]
    collation = load("MEIHUA-TIME-ANCHOR-CASE-COLLATION-B1037.json")["case_matrix"]
    earlier = {r["key"]: r for r in load("CASTING-EXAMPLES-AND-BOUNDARY-EVIDENCE-B960.json")["paths"]}
    by_id = {row["id"]: row for row in prior}
    require(len(ROWS) == len(prior) == len(collation) == 12, "projection scope")
    require({r["id"] for r in ROWS} == set(by_id) and len(by_id) == len(ROWS), "B1040 coverage")
    old_ids = {r.get("b1037_id", r["id"]) for r in ROWS}
    require(old_ids == {r["id"] for r in collation} and len(old_ids) == len(ROWS), "B1037 coverage")
    counts = Counter()
    for row in ROWS:
        case = row["id"]
        old = by_id[case]
        counts[old["kind"]] += 1
        selected = [(kind, text) for kind, text, use in old["anchors"] if use]
        if case == "C07_HOUSE":
            require(selected == [("house_construction_start_or_other", "屋宅初创之时")], "house basis")
            require(row.get("house_origin_event_kind") == "unspecified_by_source", "invented origin")
            selected = [("house_origin", selected[0][1])]
        record = project(row)
        snapshot = deepcopy(record)
        errors, _ = inspect_record(record)
        require(not errors and record == snapshot, (case, errors))
        anchors = record["time_anchors"]
        require([(a["anchor_type"], a["raw_time_text"]) for a in anchors] == selected, case)
        require(record["casting_input"]["selected_time_anchor_ids"] == [a["anchor_id"] for a in anchors], case)
        require(all(a["normalized_local_datetime"] is None for a in anchors), case)
        require(not record["prediction"]["endpoints"] and record["outcome"]["observed_at"] is None, case)
        require(record["eligibility"]["status"] == "not_testable", case)
        if row["forecast"] is not None:
            early = earlier[row["b960_key"]]
            require(early["time_text"].replace("時", "时") == row["input"], case + " input mismatch")
            text = record["prediction"]["prediction_text"]
            require(row["narrative_note"] not in text, case + " narrative leak")
            for name, phrase in row["forecast"].items():
                require(f"{name} {phrase}" in text and phrase not in row["input"], case)
                evidence = old["forecast"] if name == "B1040整理" else early["qualification"]
                require(phrase in evidence.replace("內", "内").replace("當", "当"), case + " forecast mismatch")
            if case == "C10_OX_CALL":
                require(row["forecast"] == {"N/Q/W": "二十一日内", "K": "二十日内"}
                        and "未独立记宰杀" in early["qualification"] and "购牛" not in text, "ox distinction")
            if case == "C11_CHICKEN_CALL":
                require(row["forecast"] == {"N/Q/K": "十日内", "W": "十日当烹"}, "chicken distinction")
            if case == "C01_PLUM":
                require("次日晚" not in text, "plum narrative is not a second forecast")
            counts["unresolved_forecasts"] += 1
        counts["selected_time_inputs"] += len(selected)
    expected = {"historical_narrative_case": 7, "method_clause_not_individual_case": 5,
                "unresolved_forecasts": 5, "selected_time_inputs": 11}
    require(counts == expected, counts)
    return {"batch": "B1042", "status": "PASS", "projections": len(ROWS), **counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=[row["id"] for row in ROWS],
                        help="emit one synthetic record after verifying all rows")
    args = parser.parse_args()
    result = audit()
    if args.case:
        result = project(next(row for row in ROWS if row["id"] == args.case))
    print(json.dumps(result, ensure_ascii=False, indent=2))
