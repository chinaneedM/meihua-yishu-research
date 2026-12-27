"""B1029. Four totals on the final leaves. Preserve the discrepancy in the witness."""
import json


def evaluate(base, upper, lower, moving):
    a, b = (moving*10, upper) if moving > 3 else (lower*10, moving)
    return [base*a, base*b, base, upper+lower, moving]


def check():
    # Pi has three yang and three yin. The dictionaries vary between sections.
    rows = []
    for scheme, root, up, lo, m, recorded in [
        ("ce", 3*36+3*24, 1, 8, 5, 9374),
        ("ce", 3*36+3*24, 1, 8, 2, 14951),
        ("gui", 3*128+3*112, 6, 2, 5, 41053),
        ("gui", 3*128+3*112, 6, 2, 2, 16270),
    ]:
        terms = evaluate(root, up, lo, m)
        total = sum(terms)
        rows.append(dict(scheme=scheme, moving=m, terms=terms, printed=recorded,
                         sum=total, delta=total-recorded,
                         printed_places=f"{recorded % 10000:04d}",
                         calculated_places=f"{total % 10000:04d}"))
    assert [r["delta"] for r in rows] == [0, 0, 0, 300]
    assert rows[-1]["terms"] == [14400, 1440, 720, 8, 2]
    assert [r["printed_places"] for r in rows] == ["9374", "4951", "1053", "6270"]
    assert rows[-1]["calculated_places"] == "6570"
    residual = rows[-1]["printed"] - 8 - 2
    # Any integer base would require the residual to be divisible by 23.
    assert divmod(residual, 23) == (706, 22)
    assert residual % 16 == 4
    alt = 3*129 + 3*112
    counter = [sum(evaluate(alt, 6, 2, m)) for m in [5, 2]]
    assert counter == [41224, 16639]
    return dict(readings=rows, after_fixed_addends=residual, residue_mod_23=residual % 23,
                residue_mod_16=residual % 16, using_129_for_yang=counter)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
