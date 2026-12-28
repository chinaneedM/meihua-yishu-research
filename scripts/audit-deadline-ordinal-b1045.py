"""Check receipts, align case identities, and test hypothetical day counts offline."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def read(n):
    path, = DOCS.glob(f"*-B{n}.json")
    return json.loads(path.read_bytes())


def main():
    checks = 0

    def check(condition, why):
        nonlocal checks
        if not condition:
            raise ValueError(why)
        checks += 1

    audit = read(1045)
    source = audit["witness"]
    frames = (4, 5, 6, 60, 61, 62, 109, 110, 111, 112, 113)
    check([p["frame"] for p in audit["receipts"]] == list(frames), "scope")
    for item in audit["receipts"]:
        old = read(int(item["receipt"][1:]))["witnesses"]["s"]
        img = old["images"][str(item["frame"])]
        check(all(old[k] == v for k, v in source.items()), "witness")
        check(img["sha256"] == item["sha256"] and
              img["canvas"].endswith("/" + str(item["frame"])), "image")
    check([(x["chapter"], x["points_to"], x["deadline_numbers"])
           for x in audit["same_book"]] == [(27, [54, 55], []), (56, [55], [])],
          "references do not add deadlines")
    cases = read(1044)["fixed_inputs"]
    japan = read(971)["rows"][2:]
    records = audit["rows"]
    check([r["case"] for r in records] == list(cases) and
          [r["chapter"] for r in records] == list(range(53, 58)), "order")
    expected = [("五日の中", "五日目", "友家作客"), ("十七日以内", "その通り", None),
                ("二十一日以内", "第二十一日", "有人来买牛"), ("十日以内", "第十日", "客来"),
                ("十日を過ぎず", "十日目", "有人伐木")]
    model = audit["calendar_probe"]
    offsets = {}
    for r, numbers, tokens in zip(records, japan, expected, strict=True):
        key = r["case"]
        c = cases[key]
        name, frame, upper, lower, _, line, hour, total, _ = numbers
        check((name, [upper, lower, hour], line) == (c["name"], c["parts"], c["line"])
              and total == sum(c["parts"]) and frame in frames, key + " calculation")
        n = r["deadline"]
        check(n == c["forecast_numeral"] and n * (2 if key == "old" else 1) == total,
              key + " forecast only")
        check((r["limit_form"], r["narrative_form"], r["first_dated_action"]) == tokens,
              key + " attribution")
        k = r["ordinal"]
        if key == "boy":
            check(k is None and r["setting"] == "strolling" and
                  c["trigger_motion"] == "unreported", "do not transfer details")
            continue
        check(k == n, key + " narrated numeral")
        offsets[key] = [k - 1, k]
        # Offset 0 denotes D. In the second convention day 1 is D+1.
        limits = [range(start, start + n) for start in (0, 1)]
        matrix = [[day in window for day in offsets[key]] for window in limits]
        check(matrix == model["membership"] == [[True, False], [True, True]],
              key + " hypothesis")
    check(offsets == model["offsets"] and len(offsets) == 4, "ordinal scope")
    check(model["separate_slaughter_day"] is None and not model["hours_assigned"]
          and not model["unique_calendar_origin"], "unobserved fields")
    ox = {r["witness"]: r["limit"] for r in read(1043)["readings"] if r["case"] == "ox"}
    check(ox == dict(N=21, Q=21, K=20, W=21), "retain other witnesses")
    check(not any(v for k, v in audit["ledger"].items() if k.startswith("new_")),
          "no new testimony")
    print(f"B1045 {checks} checks, 11 receipts, 5 forecasts, 4 ordinal narratives")
    if checks != audit["verification"]["checks"]:
        raise ValueError("check count")


if __name__ == "__main__":
    main()
