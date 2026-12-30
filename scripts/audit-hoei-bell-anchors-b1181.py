"""B1181: replay the modern reconstruction, not an observed historical or casting time."""
from pathlib import Path
from fractions import Fraction
import json

ROOT = Path(__file__).resolve().parents[1]


def r(x, n):
    return (x - 1) % n + 1


def check(d):
    report = d['report']
    a, b = report['dawn_standard_minute'], report['dusk_standard_minute']
    day, night = b - a, 1440 - (b - a)
    branches = report['branch_order']
    indices = dict(zip('子丑寅卯辰巳午未申酉戌亥', range(1, 13)))
    exact = [Fraction(a) + Fraction(i * day, 6) for i in range(6)]
    exact += [Fraction(b) + Fraction(i * night, 6) for i in range(6)]
    rounded = [int(x + Fraction(1, 2)) % 1440 for x in exact]

    def classify(t, center):
        u = t + 1440 if t < a else t
        if center:
            i = min(range(12), key=lambda j: abs((u - exact[j] + 720) % 1440 - 720))
        else:
            i = max(j for j in range(12) if exact[j] <= u)
        return branches[i]

    def probe(t):
        br = [classify(t, False), classify(t, True)]
        h = [indices[x] for x in br]
        s = d['candidate_probe']['same_date_sum']
        return dict(minute=t, branch=br, operands=h,
                    lower=[r(s + x, 8) for x in h], moving=[r(s + x, 6) for x in h])

    probes = [probe(360), probe(450)]
    tests = {
        'twelve_anchors': len(branches) == len(exact) == 12,
        'day_night_sum': day + night == 1440,
        'day_night_distinct': day != night,
        'printed_rounding': rounded == report['printed_bell_standard_minutes'],
        'branch_index': all(indices[x] == (i + 3) % 12 + 1 for i, x in enumerate(branches)),
        'day_six_and_night_six': (day, night) == (661, 779) == (report['day_minutes'], report['night_minutes']),
        'phase_probe_one': probes[0] == d['candidate_probe']['cases'][0] == dict(minute=360, branch=['寅','卯'], operands=[3,4], lower=[7,8], moving=[3,4]),
        'phase_probe_two': probes[1] == d['candidate_probe']['cases'][1] == dict(minute=450, branch=['卯','辰'], operands=[4,5], lower=[8,1], moving=[4,5]),
        'not_actual_cast': d['candidate_probe']['status'] == '纯形式反事实，不是历史占例' and d['dispatch']['independent_clock_observation'] is False,
        'old_edition_boundary_unresolved': d['old_edition_boundary'] is None and d['dispatch']['original_page_verified'] is False and not d['clock']['calibration_record'],
    }
    if not all(tests.values()):
        raise ValueError([k for k, v in tests.items() if not v])
    return tests


if __name__ == '__main__':
    receipt = json.loads((ROOT/'docs/HOEI-BELL-ANCHORS-B1181.json').read_text())
    tests = check(receipt['data'])
    if tests != receipt['review']['checks']:
        raise ValueError('test receipt')
    print(f'B1181 PASS {len(tests)} checks; 12 reconstructed bell anchors; 2 synthetic phase probes; no historical casting clock assigned')
