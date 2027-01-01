"""Compare same main pair and same moving line within each example's numbered month."""
from pathlib import Path
import json
import runpy

src = runpy.run_path(str(Path(__file__).with_name("check-house-conditions-b1286.py")))
catalog = {(h, n): z for h, n, z, _, _ in src["catalog"]()}
numbers = " 乾兑离震巽坎艮坤"
by_pair = {z[:2]: h for (h, _), z in catalog.items()}


def cast(y, m, d, hour):
    q = y + m + d
    total = q + hour
    pair = numbers[q % 8 or 8] + numbers[total % 8 or 8]
    return by_pair[pair], total % 6 or 6


def check():
    out = {}
    for name, y, m, day, hour, line in [("革",5,12,17,9,1), ("姤",6,3,16,4,5)]:
        target = cast(y,m,day,hour)
        assert target == (name,line)
        for length in (29,30):
            rows = []
            for d in range(1,length+1):
                for t in range(1,13):
                    k = cast(y,m,d,t)
                    delta = d-day+t-hour
                    # Independent necessary and sufficient difference conditions.
                    same = (d-day) % 8 == 0 and delta % 8 == 0
                    exact = (d-day) % 8 == 0 and delta % 24 == 0
                    assert same == (k[0] == name)
                    assert exact == (k == target) == (catalog[k] == catalog[target])
                    if same:
                        rows.append([d,t,k[1],catalog[k],exact,d>day])
            if length == 29:
                out[name] = rows
            assert rows == out[name]
        assert not any(r[4] and r[1]==hour and r[0]!=day for r in rows)
    assert [len(r) for r in out.values()] == [8,6]
    assert [[[d,t] for d,t,n,z,e,l in rows if e] for rows in out.values()] == [
        [[1,1],[17,9],[25,1]], [[8,12],[16,4]]]
    assert [[sum(r[5] for r in rows),sum(r[4] and r[5] for r in rows)] for rows in out.values()] == [[2,1],[2,0]]
    return out


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False))
