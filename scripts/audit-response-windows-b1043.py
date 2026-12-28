"""B1043. Fixed-offset, minute-resolution counterexamples, never historical timestamps."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DAY = 1440
AUDIT = ROOT / "docs/RESPONSE-WINDOWS-B1043.json"


def bounds(anchor, days, rollover=0):
    """Intervals are [start, stop). D0 is the start of the day containing anchor."""
    if (type(anchor) is not int or type(days) is not int or days <= 0
            or type(rollover) is not int or not 0 <= rollover < DAY):
        raise ValueError("integer minute, positive day count and a day boundary required")
    d0 = (anchor - rollover) // DAY * DAY + rollover
    d1, dn = d0 + DAY, d0 + days * DAY
    return {
        "within_today_first": (anchor, dn),
        "within_tomorrow_first": (d1, dn + DAY),
        "within_later_deadline": (anchor, dn + DAY),
        "within_elapsed": (anchor, anchor + days * DAY),
        "ordinal_today_first": (max(anchor, dn - DAY), dn),
        "ordinal_tomorrow_first": (dn, dn + DAY),
        "next_calendar_day": (d1, d1 + DAY),
    }


def admit(interval, event):
    return None if event is None else interval[0] <= event < interval[1]


def stamp(t):
    d, clock = divmod(t, DAY)
    return f"D{d:+d} {clock // 60:02d}:{clock % 60:02d}"


def matrix():
    t = DAY - 10
    probes = [t + 5, 2 * DAY + 720, 9 * DAY + 720, 10 * DAY + 720, t + 10 * DAY]
    return [{"at": stamp(p), "admitted": [key for key, iv in bounds(t, 10).items()
                                         if admit(iv, p)]} for p in probes]


def verify(data):
    checked = []

    def check(name, ok):
        if not ok or name in checked:
            raise ValueError(name)
        checked.append(name)

    rows = {(r["case"], r["witness"]): r for r in data["readings"]}
    check("balanced_records", len(rows) == len(data["readings"]) == 20 and
          set(rows) == {(k, w) for k in ("plum", "peony", "ox", "chicken", "branch") for w in "NQKW"})
    check("locators", all(r["locator"] and r["forecast"] and r["report"] and r["status"]
                          for r in rows.values()))
    check("ox_different_limits", [rows["ox", w]["limit"] for w in "NQKW"] == [21, 21, 20, 21])
    check("purchase_not_killing", all(rows["ox", w]["kill_day"] is None for w in "NQKW"))
    check("plum_missingness", rows["plum", "K"]["status"] == "fragment"
          and rows["plum", "W"]["status"] == "no_separate_report")
    check("prediction_specificity", [rows["plum", w]["body_part_in_forecast"] for w in "NQKW"]
          == [False, False, None, True])
    check("peony_hours", all(rows["peony", w]["roles"] == ["卯", "翌午", "次午"] for w in "NQKW"))
    check("chicken_wording", [rows["chicken", w]["within_word"] for w in "NQKW"]
          == [True, True, True, False])
    check("branch_insertion", rows["branch", "K"]["within_word"] == "marginal"
          and all(rows["branch", w]["within_word"] is False for w in "NQW"))
    check("branch_intent", rows["branch", "K"]["status"] == "intention_reading"
          and all(rows["branch", w]["status"] == "felling_report" for w in "NQW"))
    check("no_scoring", data["ledger"]["new_predictive_validation"] == 0
          and data["ledger"]["new_cases"] == 0)
    a = DAY - 10
    b = bounds(a, 10)
    check("counterexample_table", matrix() == data["minute_probes"])
    check("first_calendar_deadline", b["within_today_first"] == (1430, 14400))
    check("tomorrow_calendar_deadline", b["within_tomorrow_first"] == (1440, 15840))
    check("same_end_different_start", not admit(b["within_tomorrow_first"], a + 5)
          and admit(b["within_later_deadline"], a + 5))
    check("within_not_ordinal", admit(b["within_today_first"], 2 * DAY)
          and not admit(b["ordinal_today_first"], 2 * DAY))
    check("ordinal_change", admit(b["ordinal_today_first"], 9 * DAY + 720)
          and not admit(b["ordinal_tomorrow_first"], 9 * DAY + 720))
    check("elapsed_not_civil", admit(b["within_elapsed"], 10 * DAY + 720)
          and not admit(b["within_today_first"], 10 * DAY + 720))
    end = a + 10 * DAY
    check("endpoint_convention", not admit(b["within_elapsed"], end)
          and b["within_elapsed"][0] <= end <= b["within_elapsed"][1])
    check("one_minute_later", admit(b["within_later_deadline"], end + 1)
          and not admit(b["within_elapsed"], end + 1))
    check("next_day_is_not_24_hours", b["next_calendar_day"][0] - a == 10
          and b["next_calendar_day"][1] - a == 1450)
    # One next-day target can be well before or after 24 elapsed hours.
    check("next_noon", admit(b["next_calendar_day"], DAY + 720)
          and DAY + 720 - a == 730 and DAY + 720 - 360 == 1800)
    check("anchor_event_change", bounds(a + 20, 10)["next_calendar_day"] == (2 * DAY, 3 * DAY)
          and bounds(a + 20, 10)["within_elapsed"][1] - end == 20)
    check("boundary_change", bounds(a, 10, 23 * 60)["next_calendar_day"] == (2820, 4260)
          and not admit(bounds(a, 10, 23 * 60)["next_calendar_day"], DAY + 720))
    check("no_date_no_decision", all(admit(iv, None) is None for n in (20, 21)
                                     for iv in bounds(a, n).values()))
    check("one_day_and_midnight", bounds(a, 1)["ordinal_today_first"] == (a, DAY)
          and bounds(0, 1)["within_elapsed"] == bounds(0, 1)["within_today_first"])
    check("order_and_translation", all(
        lo >= t and hi > lo and bounds(t + DAY, n, cut)[name] == (lo + DAY, hi + DAY)
        and admit((lo, hi), lo) and admit((lo, hi), hi - 1) and not admit((lo, hi), hi)
        for t in (-1, 0, 1, 1379, 1380, 1430, 1439, 1440)
        for cut in (0, 1380) for n in (1, 10, 20, 21)
        for name, (lo, hi) in bounds(t, n, cut).items()))
    check("disjoint_alternatives", all(bounds(t, n)["ordinal_today_first"][1] ==
          bounds(t, n)["ordinal_tomorrow_first"][0] for t in (0, 1430) for n in (1, 10, 20, 21)))
    check("signed_day_indices", bounds(-1, 1)["next_calendar_day"] == (0, DAY))
    check("reproducible_receipts", len(data["receipts"]["iiif"]) == 14 and
          len(data["receipts"]["pdf_pages"]) == 10)
    check("receipt_binding", all(old == reference[k]
                                 for k, old in data["receipts"]["iiif"].items()))
    check("bounded_next", data["next"].startswith("B1044") and len(data["next"]) < 400)
    if len(checked) != data["verification"]["checks"]:
        raise ValueError("check count drift")
    return {"status": "PASS", "passed": len(checked), "witness_slots": len(rows),
            "illustrative_minutes": len(matrix()), "empirical_predictions": 0}


reference = json.loads((ROOT / "docs/CASTING-EXAMPLES-AND-BOUNDARY-EVIDENCE-B960.json").read_bytes())["image_index"]
if __name__ == "__main__":
    print(json.dumps(verify(json.loads(AUDIT.read_bytes()))))
