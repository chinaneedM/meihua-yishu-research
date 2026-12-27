"""B1012. Historical integer units of Chokei Senmyoreki Sanpo, not SI seconds."""
import json

BRANCH = "子丑寅卯辰巳午未申酉戌亥"
SEC = 8  # one fen = eight subunits here
DAY = 8400 * SEC
CYCLE = 60 * DAY
YEAR_REM = 44055 * SEC
STEP = 15 * DAY + 1835 * SEC + 5
HOUR = 700 * SEC
KE = 84 * SEC


def stamp(value):
    day, fraction = divmod(value % CYCLE, DAY)
    h, within = divmod(fraction + HOUR//2, HOUR)
    k, rem = divmod(within, KE)
    return ["甲乙丙丁戊己庚辛壬癸"[day % 10]+BRANCH[day % 12],
            BRANCH[h % 12], k, rem//SEC, rem % SEC]


def check():
    assert 24 * STEP == 360 * DAY + YEAR_REM
    assert HOUR*12 == KE*100 == DAY
    base = (7070138 + 1650 - 822) * YEAR_REM % CYCLE
    assert base == 95130 * SEC
    assert 7070966*44057 % 504000 == 125062  # disputed last digit on image 10
    assert stamp(base) == ["乙亥", "辰", 3, 28, 0]
    # Keian 3. Match five printed almanac entries to whole fen, not rounded fen.
    printed = [(3, "庚申", "子", 2, 18), (5, "辛卯", "巳", 4, 22),
               (9, "壬辰", "辰", 0, 0), (17, "甲午", "子", 8, 13),
               (26, "辛亥", "子", 4, 70)]
    controls = []
    for n, *expected in printed:
        actual = stamp(base + n*STEP)
        assert actual[:-1] == expected
        controls.append([n, *actual])
    target = (7070138 + 1673 - 822) * YEAR_REM % CYCLE
    assert target == (base + 23*YEAR_REM) % CYCLE == 100395*SEC
    trace = []
    for n in range(6):
        v = (target + n*STEP) % CYCLE
        trace.append([n, v//DAY, v % DAY//SEC, v % SEC])
    assert trace[-1] == [5, 28, 373, 1]
    instant = target + 5*STEP
    assert stamp(instant) == ["壬辰", "丑", 0, 23, 1]
    assert stamp(instant - 1)[:-1] == stamp(instant)[:-1]
    assert ((28 - 8) % 60) + 1 == 21  # 壬申 first day
    possible = [v for v in range(DAY) if stamp(v)[1:3] == ["子", 5]]
    assert possible == list(range(70*SEC, 154*SEC))
    assert stamp(350*SEC-1)[1] == "子" and stamp(350*SEC)[1] == "丑"
    return dict(keian_3_controls=controls, computed_solstice=stamp(base),
                steps_from_winter_solstice=trace, kanbun_13=stamp(instant),
                zi_fifth_ke_fen_half_open=[70, 154], chou_starts_at_fen=350,
                across_boundary_subunits=instant % DAY - 350*SEC)


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
