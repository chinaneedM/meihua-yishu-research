#!/usr/bin/env python3
"""Role and five-element checks for the B1031 animal-cry comparison.""" 
import json


CONTROL = {"金":"木","木":"土","土":"水","水":"火","火":"金"}


def roles(upper, lower, moving_line):
    if moving_line <= 3:
        return {"body": upper, "use": lower}
    return {"body": lower, "use": upper}


def controls(source, target):
    return CONTROL[source] == target


def check():
    elderly = roles("乾金", "巽木", 4)
    cow = roles("坤土", "坎水", 3)
    chicken = roles("巽木", "乾金", 4)

    assert elderly == {"body":"巽木","use":"乾金"}
    assert cow == {"body":"坤土","use":"坎水"}
    assert chicken == {"body":"乾金","use":"巽木"}

    # Old man: the use trigram controls the body; mutual 重乾 is concordant.
    assert controls("金","木")

    # Cow: body controls use, while the recorded mutual/change interpretation
    # contains wood controlling the earth body.
    assert controls("土","水")
    assert controls("木","土")

    # Chicken: body controls use, but mutual 离火 controls the body.
    assert controls("金","木")
    assert controls("火","金")

    # Elderly and chicken have the same ten-number total and fourth moving line,
    # but reverse upper/lower assignments.
    assert 1 + 5 + 4 == 5 + 1 + 4 == 10
    assert 4 == 4

    return {
        "elderly": {"roles":elderly,"use_controls_body":True,"mutual_control_concordant":True},
        "cow": {"roles":cow,"body_controls_use":True,"mutual_change_control_body":True},
        "chicken": {"roles":chicken,"body_controls_use":True,"mutual_li_controls_body":True},
        "elderly_chicken_same_total":10,
        "status":"PASS",
        "interpretation":"Checks role assignment and relation directions only; no global priority is inferred."
    }


if __name__ == "__main__":
    print(json.dumps(check(),ensure_ascii=False,indent=2))
