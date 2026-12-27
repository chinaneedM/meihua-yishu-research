"""B962. Reverse the printed constraints separately from comparing dates."""
from pathlib import Path
from datetime import date
import argparse
import json

HERE = Path(__file__).resolve()
DOCS = HERE.parents[1] / "docs"
AUDIT = DOCS / "HOUSEHOLD-MONTH-AND-STROKE-CONTROLS-B962.json"
# Numbers run 1..8 from Qian through Kun. Least significant line is bottom.
BITS = (7, 3, 5, 1, 6, 2, 4, 0)
NAMES = ("王", "田", "韓")
STROKES = (4, 6, 21)
YEARS = tuple(range(1903, 2101, 12))


def pack(pair):
    u, l = pair
    return (BITS[u-1] << 3) | BITS[l-1]


def pair(bits):
    return [BITS.index(bits >> 3)+1, BITS.index(bits & 7)+1]


def layout(p, line):
    b = pack(p)
    inner = pair(((b >> 2 & 7) << 3) | (b >> 1 & 7))
    target = pair(b ^ (1 << (line-1)))
    return dict(primary=p, moving=line, inner=inner, changed=target,
                body=p[0 if line <= 3 else 1], use=p[1 if line <= 3 else 0],
                six_sum=sum(p + inner + target))


def cast(m, s, hour=7):
    upper = 3 + m + 1 + s
    total = upper + hour
    return dict(upper_sum=upper, total=total,
                **layout([upper % 8 or 8, total % 8 or 8], total % 6 or 6))


def inverse_and_controls():
    # The two printed horizontal strokes are not taken as a hexagram name.
    goal = [5, 2]  # Zhong Fu
    candidates = [layout(pair(pack(goal) ^ (1 << (k-1))), k) for k in range(1, 7)]
    assert all(x["changed"] == goal for x in candidates)
    by_inner = [x for x in candidates if sorted(x["inner"]) == [7, 8]]
    by_roles = [x for x in candidates if (x["body"], x["use"]) == (5, 4)]
    by_sum = [x for x in candidates if x["six_sum"] == 31]
    assert by_inner == by_roles == by_sum == [candidates[1]]
    assert by_inner[0]["primary"] == [5, 4]
    # Independently stated starting/ending pairs for Wang and Tian.
    desired = [([4, 3], [4, 4]), ([6, 5], [8, 5]), (by_inner[0]["primary"], goal)]
    def matches(m, s, i, hour=7, require_change=True):
        z = cast(m, s, hour)
        return z["primary"] == desired[i][0] and (not require_change or z["changed"] == desired[i][1])
    fits = {}
    for i, s in enumerate(STROKES):
        fits[NAMES[i]] = [[m, h] for m in range(1, 13) for h in range(1, 13) if matches(m, s, i, h)]
        assert fits[NAMES[i]] == [[12, 7]]
    no_line = [m for m in range(1, 13) if all(
        matches(m, s, i, require_change=False) for i, s in enumerate(STROKES))]
    assert no_line == [4, 12]
    # One representative of each residue class. No claim about actual stroke ranges.
    aliases = {}
    for m in range(1, 13):
        found = []
        for i in range(3):
            only, = [s for s in range(1, 25) if matches(m, s, i)]
            found.append(only)
        aliases[str(m)] = found
    assert aliases["11"] == [5, 7, 22] and aliases["12"] == list(STROKES)
    assert cast(11, 6) == cast(12, 5)
    assert all(matches(12, s+24, i) for i, s in enumerate(STROKES))
    observed = [cast(12, s) for s in STROKES]
    assert [a["six_sum"] for a in observed] == [22, 29, 31]
    assert [a["total"] for a in observed] == [27, 29, 44]
    assert [a["inner"] for a in observed] == [[2, 5], [3, 2], [7, 8]]
    assert cast(11, 6)["six_sum"] == cast(12, 6)["six_sum"] == 29
    assert cast(11, 6)["moving"] != cast(12, 6)["moving"]
    assert all(not matches(11, s, i) for i, s in enumerate(STROKES))
    return dict(han_candidates=candidates, original=observed, month_11=[cast(11, s) for s in STROKES],
                fixed_strokes_month_hour=fits, no_line_months=no_line, freely_shifted_strokes=aliases)


def read_tables(root):
    # Apply the date/weekday and 24-term checks for the exact annual files.
    import hashlib
    import re
    from datetime import timedelta
    files, rows = {}, []
    for y in YEARS:
        calendar, terms = {}, {}
        for yr, branch in ((y-1, "寅"), (y, "卯")):
            name = f"T{yr}c.txt"
            raw = (root / name).read_bytes()
            lines = raw.decode("utf-8-sig").splitlines()
            assert branch in lines[0] and str(yr) in lines[0]
            d = date(yr, 1, 1)
            for n, line in enumerate(lines, 1):
                m = re.match(r"(\d+)年(\d+)月(\d+)日\s+(\S+)\s+星期([一二三四五六日])\s*(\S*)", line)
                if not m:
                    continue
                assert date(*map(int, m.groups()[:3])) == d and d.year == yr
                assert m[5] == "一二三四五六日"[d.weekday()]
                calendar[d] = (m[4], n)
                if m[6]:
                    terms[yr, m[6]] = d
                d += timedelta(days=1)
            assert d == date(yr+1, 1, 1) and sum(a == yr for a, _ in terms) == 24
            files[str(yr)] = dict(url="https://www.hko.gov.hk/tc/gts/time/calendar/text/files/" + name,
                                  sha256=hashlib.sha256(raw).hexdigest(), days=(d-date(yr, 1, 1)).days)
        spring, = [d for d, (label, _) in calendar.items() if d.year == y and label == "正月"]
        t, = [d for d, (label, _) in calendar.items() if date(y-1, 12, 1) <= d < spring and label == "十二月"]
        assert (spring-t).days in (29, 30) and calendar[t+timedelta(days=1)][0] == "初二"
        dates = [t, terms[y-1, "大雪"], terms[y, "小寒"], terms[y, "立春"], spring]
        rows.append(dict(dates=list(map(str, dates)), lines=[calendar[d][1] for d in dates]))
    return dict(files=files, rows=rows)


def check_dates(tables):
    assert len(tables["files"]) == 34
    assert sum(r["days"] for r in tables["files"].values()) == 12410
    before, after = [], []
    assert len(tables["rows"]) == len(YEARS)
    for y, row in zip(YEARS, tables["rows"]):
        t, snow, cold, li, new = map(date.fromisoformat, row["dates"])
        assert snow.year == y-1 and cold.year == li.year == new.year == y
        assert snow < t < li and snow < cold < li and (new-t).days in (29, 30)
        assert t != cold  # No same-day cases. Do not invent a time of day for a term.
        (before if t < cold else after).append(str(t))
    assert (len(before), len(after)) == (8, 9)
    return dict(before_cold=before, after_cold=after)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--raw", type=Path)
    raw = p.parse_args().raw
    data = json.loads(AUDIT.read_text(encoding="utf-8"))
    assert inverse_and_controls() == data["arithmetic"]
    assert check_dates(data["tables"]) == data["dates"]
    if raw:
        assert read_tables(raw) == data["tables"]
    print("PASS B962", "17 calendar controls", "3 separate inversions", "6 Han alternatives",
          "raw checked" if raw else "snapshot")
