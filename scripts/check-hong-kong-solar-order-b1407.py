"""Hong Kong, 2019-02-04. USNO approximation, in seconds from HKT midnight."""
import datetime as dt
import math


def equation(seconds):
    # UTC as a working approximation. Do not treat this as subsecond ephemeris time.
    d = (dt.date(2019, 2, 4) - dt.date(2000, 1, 1)).days + (seconds / 3600 - 20) / 24
    g = math.radians((357.529 + 0.98560028*d) % 360)
    q = (280.459 + 0.98564736*d) % 360
    lon = math.radians(q + 1.915*math.sin(g) + 0.020*math.sin(2*g))
    ob = math.radians(23.439 - 0.00000036*d)
    ra = math.degrees(math.atan2(math.cos(ob)*math.sin(lon), math.cos(lon)))
    return ((q - ra + 180) % 360 - 180) * 240


OFFSET = (114 + 10/60 + 27.6/3600 - 120) * 240


def clocks(t):
    return (t, t + OFFSET, t + OFFSET + equation(t))


def invert(hour, index):
    left, right = 0., 86400.
    for _ in range(45):
        m = (left+right)/2
        if clocks(m)[index] < 3600*hour:
            left = m
        else:
            right = m
    return right


def check():
    term = 11*3600 + 14*60
    transitions = [invert(11, i) for i in range(3)]
    noon = invert(12, 2)
    assert transitions[0] < term < transitions[1] < transitions[2]
    assert abs(noon - (12*3600 + 37*60)) < 60
    assert [math.floor(x / 3600) for x in clocks(term)] == [11, 10, 10]
    return {"term": term, "offset": OFFSET, "equation": equation(term),
            "solar_noon": noon, "hour_boundaries": transitions,
            "readings_at_term": clocks(term)}


if __name__ == "__main__":
    print(check())
