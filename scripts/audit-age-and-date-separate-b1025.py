"""B1025. Test only the route printed in the Guide, plus explicit controls."""
import json
import runpy
from pathlib import Path

b = runpy.run_path(str(Path(__file__).with_name("audit-stroke-inputs-b992.py")))
build, rem = b["build"], b["rem"]


def check():
    age, y, d, h = 29, 5, 16, 9
    l, u = rem(age, 8), rem(y+3+d, 8)
    printed = build(u, l, u+l+h)
    assert (u, l, printed["total"], printed["move"]) == (8, 5, 22, 4)
    assert [printed[k] for k in ("original", "nuclear", "result")] == ["升", "归妹", "恒"]
    raw = build(u, l, age+y+3+d+h)
    assert (raw["total"], raw["move"]) == (62, 2)
    assert raw["result"] != printed["result"]
    months = [m for m in range(1, 13) if rem(y+m+d, 8) == u]
    assert months == [3, 11]
    control = build(u, y+3+d+h, y+3+d+h)
    # Check the rule on two other trigram pairs and hours on the previous leaf.
    examples = [build(a, z, a+z+t) for a, z, t in [(5, 7, 7), (4, 3, 5)]]
    assert [(v["original"], v["total"], v["move"], v["result"]) for v in examples] == [
        ("渐", 19, 1, "家人"), ("丰", 12, 6, "离")]
    # At a fixed age and time, changing only the date total by eight does nothing.
    for m in months:
        upper = rem(y+m+d, 8)
        assert build(upper, l, upper+l+h) == printed
    return dict(age=age, date_inputs=[y, 3, d], date_sum=24, printed=printed,
                raw_control=raw, ordinary_date_control=control, controls_at_fixed_age=months,
                independent_examples=examples)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
