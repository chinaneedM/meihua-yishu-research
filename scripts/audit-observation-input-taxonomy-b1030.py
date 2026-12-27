#!/usr/bin/env python3
"""Deterministic arithmetic probes for B1030; these are not canonical rules."""
import json


def rem(value, divisor):
    result = value % divisor
    return divisor if result == 0 else result


def check():
    knock = {
        "first_burst": 1,
        "second_burst": 5,
        "hour": 10,
    }
    knock["total"] = sum(knock.values())
    knock["moving_line"] = rem(knock["total"], 6)
    assert knock["total"] == 16 and knock["moving_line"] == 4

    speech = {"upper_tone_sum": 8, "lower_tone_sum": 5}
    speech["total"] = speech["upper_tone_sum"] + speech["lower_tone_sum"]
    speech["moving_line"] = rem(speech["total"], 6)
    assert speech["total"] == 13 and speech["moving_line"] == 1

    age = {"years": 29, "date_sum": 24, "hour": 9}
    age["inner"] = rem(age["years"], 8)
    age["outer"] = rem(age["date_sum"], 8)
    age["total"] = age["inner"] + age["outer"] + age["hour"]
    age["moving_line"] = rem(age["total"], 6)
    assert (age["inner"], age["outer"], age["total"], age["moving_line"]) == (5, 8, 22, 4)

    n, h = 9, 1
    object_count = {
        "object_count": n,
        "hour": h,
        "upper": rem(n, 8),
        "common_text_lower": rem(h, 8),
        "korean_annotated_lower": rem(n + h, 8),
        "derived_upper_plus_hour": rem(rem(n, 8) + h, 6),
        "raw_count_plus_hour_control": n + h,
        "raw_count_control_moving_line": rem(n + h, 6),
    }
    assert object_count["upper"] == 1
    assert object_count["common_text_lower"] == 1
    assert object_count["korean_annotated_lower"] == 2
    assert object_count["derived_upper_plus_hour"] == 2
    assert object_count["raw_count_control_moving_line"] == 4

    bird = {"birds": 6, "south_direction": 3, "observed_time": 8}
    bird["total"] = sum(bird.values())
    bird["moving_line"] = rem(bird["total"], 6)
    assert bird["total"] == 17 and bird["moving_line"] == 5

    return {
        "knock_sequence": knock,
        "speech_tone": speech,
        "furuichi_age": age,
        "object_count_variant_control": object_count,
        "bird_group": bird,
        "status": "PASS",
        "interpretation": "Arithmetic checks only; variant choice remains witness-specific."
    }


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
