"""B1013. Reconstruct the Senmyo motsu day, using the example's own units."""
from pathlib import Path
import json
import runpy

old = runpy.run_path(str(Path(__file__).with_name("audit-senmyo-half-branch-b1012.py")))
DAY, STEP, SEC = (old[k] for k in ("DAY", "STEP", "SEC"))
YEAR = STEP * 24 // SEC
EXCESS = YEAR - 360 * 8400


def locate(year, n):
    v = (7070138 + year - 822)*EXCESS*SEC + n*STEP
    day, sub = divmod(v % (60*DAY), DAY)
    if sub < 6564*SEC + 3:
        return None
    # Image 14: multiply whole fen by 360 and remainder by 45.
    f, s = divmod(sub, SEC)
    diff = YEAR - (360*f + 45*s)
    offset, rem = divmod(diff, EXCESS)
    return dict(start=day, fen=f, sub=s, difference=diff, offset=offset,
                remainder=rem, day=(day+offset) % 60,
                name=old["stamp"](v + offset*DAY)[0])


def check():
    assert YEAR == 3068055 and EXCESS == 44055
    # A long interval has 16 rather than 15 date steps between adjacent qi.
    for r in range(DAY):
        assert (r >= 6564*SEC+3) == ((r+STEP)//DAY == 16)
    example = locate(1650, 3)
    assert (example["difference"], example["offset"], example["remainder"],
            example["name"]) == (102780, 2, 14670, "壬戌")
    rain = locate(1673, 4)
    assert rain["name"] == "戊子" and (rain["day"]-8) % 60 + 1 == 17
    assert locate(1673, 5) is None
    return dict(keian_3=example, kanbun_13_rain_water=rain,
                theoretical_ordinal_from_ren_shen=17, possible_start_fractions=DAY)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
