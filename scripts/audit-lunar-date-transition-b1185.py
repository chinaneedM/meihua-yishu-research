"""B1185: synthetic date-boundary audit, not historical calendar conversion."""
import json
from collections import Counter
from pathlib import Path

def edges():
    for y in range(1,13):
        for m in range(1,13):
            for length in (29,30):
                for d in range(1,length):
                    yield y+m+d,y+m+d+1
                yield y+m+length,y+m+1
                yield y+m+length,(y+m+2 if m<12 else y%12+3)

def main():
    data=json.loads(Path("docs/LUNAR-DATE-TRANSITION-IDENTIFIABILITY-B1185.json").read_text(encoding="utf-8"))["data"]
    c=Counter(b-a for a,b in edges())
    h=Counter(b-a for a in range(1,13) for b in range(1,13))
    n=sum(c.values())
    p=sum(v*sum(k for z,k in h.items() if (d+z)%24==0) for d,v in c.items())
    u=sum(v for d,v in c.items() if d%8==0)
    f=sum(v*sum(k for z,k in h.items() if (d+z)%24==0) for d,v in c.items() if d%8==0)
    actual={"transitions":n,"pairs":n*144,"upper_equal":u,"full_equal":f,"lower_and_line_equal":p,"delta_histogram":{str(d):v for d,v in c.items()}}
    assert actual==data["counts"]
    assert n==8784 and p==94766 and u==f==0
    for row in data["rows"]:
        d=row["delta"]
        possible=[z for z,k in h.items() if (d+z)%24==0]
        assert d%8==row["mod8"] and d%24==row["mod24"]
        assert sorted(possible)==row["hour_compensation"]
        assert sum(h[z] for z in possible)==row["pair_count"]
    print(json.dumps({"result":"PASS","batch":"B1185","transitions":n,"pairs":n*144,"full_equal":f,"partial":p},separators=(",",":")))

if __name__=="__main__":
    main()
