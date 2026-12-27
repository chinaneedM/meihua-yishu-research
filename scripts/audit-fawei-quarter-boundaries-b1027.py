"""B1027. Locate disagreements, without treating a model as an emendation."""
import json

BRANCHES = "子丑寅卯辰巳午未申酉戌亥"


def slot(n):
    return [1+n//12, BRANCHES[n % 12]]


def check():
    # Conditional: begin day one at zi, contiguous periods, twelve slots per day.
    printed = 7*12 + 3
    even = (30*12)//4
    assert (printed, even) == (87, 90)
    divergent = []
    for i in range(30*12):
        literal = i//printed
        if literal == i//even:
            continue
        if not divergent or divergent[-1][1] != i:
            divergent.append([i, i+1])
        else:
            divergent[-1][1] += 1
    assert divergent == [[87, 90], [174, 180], [261, 270], [348, 360]]
    assert 4*printed == 29*12 and 4*printed != 30*12
    assert 3*30 == even and 3*29 == printed
    # The two earlier examples agree on 30 slots per model month.
    assert [slot(i) for i in (0, 29, 30, 59)] == [[1, "子"], [3, "巳"], [3, "午"], [5, "亥"]]
    missing = 30*12 - 4*printed
    assert missing == 12
    intercalary_ke = 24*5
    line_ke = 4*2
    assert (intercalary_ke, missing*line_ke) == (120, 96)
    assert intercalary_ke % line_ke == 0 and intercalary_ke//line_ke == 15
    return dict(exclusive_index_bounds=divergent,
                inclusive_day_branch_ranges=[[slot(a), slot(b-1)] for a, b in divergent],
                reclassified_slots=sum(b-a for a, b in divergent[:-1]),
                unassigned_slots=missing, ke_if_common_unit=[intercalary_ke, missing*line_ke],
                assumption="contiguous from day 1 zi, no extra intervals inserted")


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
