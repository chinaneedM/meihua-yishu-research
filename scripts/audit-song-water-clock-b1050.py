"""Check units and the winter-solstice calculation without normalizing variants away."""
from fractions import Fraction as F
from pathlib import Path
import json

DOCS = Path(__file__).resolve().parents[1] / "docs"
ZHI = "子丑寅卯辰巳午未申酉戌亥"


def read(name):
    return json.loads((DOCS / name).read_bytes())


def main():
    audit = read("SONG-WATER-CLOCK-B1050.json")
    sources = {r["id"]: r for r in read("SOURCE-REGISTRY-R1.json")["sources"]}
    count = 0

    def check(ok, message):
        nonlocal count
        if not ok:
            raise ValueError(message)
        count += 1

    for id_, rec in audit["text_rechecks"].items():
        check(sources[id_]["url"] == rec["url"] and
              sources[id_]["recheck_B1050"]["receipt"] == rec["scope"], id_)
    for r in audit["new_texts"]:
        check(sources[r["id"]]["url"] == r["url"] and not r["image_verified"], r["id"])
    expected = {"Q": [2, 3, 4, 9, 10, 11], "M": [33, 34, 36, 37]}
    for k, pages in expected.items():
        w = audit["witnesses"][k]
        check(sources[w["id"]]["url"] == w["url"], k)
        check(list(map(int, w["view_sha256"])) == pages and max(pages) <= w["pages"], k)
        check(len(w["sha256"]) == 64 and w["bytes"] > 3000000, k)
    check(audit["ledger"]["new_page_coverage"] == sum(map(len, expected.values())), "views")
    q = audit["fractions"]
    hour = F(q["day_ke"], 12)
    scale = F(86400, q["day_ke"])
    subunit = scale / q["fen_per_ke"]
    check(hour == F(q["ke_per_branch"]) == 8 + F(20, 60), "duration")
    check(hour / 2 == F(q["ke_to_center"]) == 4 + F(10, 60), "center")
    check(scale == q["normalized_seconds_per_ke"] and subunit == F(q["normalized_seconds_per_fen"]),
          "normalized units")
    check(hour / 2 * scale == q["half_branch_seconds"] == 3600, "half interval")
    for name, denominator, daily in q["variants"]:
        numerator = 20 if name == "MH-S-0092_literal" else 2
        measured = 8 + F(numerator, denominator)
        check(12 * measured == F(daily), name)
        check((measured == hour) == (name == "Q"), name)

    winter = audit["winter"]

    def moment(tag, as_start):
        branch, marker, ke, fen = winter[tag]
        check(marker == "正" and 0 <= fen < 60, tag)
        origin = hour * ZHI.index(branch) - (hour / 2 if as_start else 0)
        return (origin + ke + F(fen, 60)) * scale

    for i, key in enumerate(["normalized_from_zi_center_seconds", "if_mark_is_start_seconds"]):
        rise, setting = [moment(ev, bool(i)) for ev in ("rise", "set")]
        check([rise, setting] == winter[key], key)
        check(setting - rise == winter["duration_seconds"] == winter["day"] * scale, "day")
        check(86400 - setting + rise == winter["night"] * scale, "night")
        check((rise + setting) / 2 == winter["midpoint_seconds"][i], "midpoint")
    cow = read("HOUR-AND-DEADLINE-B1044.json")["fixed_inputs"]["ox"]
    app = audit["application"]
    a, b, h = cow["parts"]
    totals = [a + b + ZHI.index(z) + 1 for z in app["labels"]]
    check(totals == app["totals"] and totals[1] == a + b + h, "external time only")
    check([(t - 1) % 6 + 1 for t in totals] == app["lines"] and
          app["lines"][1] == cow["line"], "moving line")
    check(not app["universal_shift_applied"] and not audit["ledger"]["new_rules"], "scope")
    print(f"B1050 {count} checks, 10 image positions, 3 literal readings, 2 winter models")
    if count != audit["verification"]["checks"]:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
