"""B970. Independent line arithmetic, historical date controls and HKO sample.
No automatic retrieval. --raw points to a local folder containing annual Tyyyyc.txt.
--liu points to a saved MH-S-0354 HTML. --solar needs pyswisseph 2.10.3.2.
"""
from argparse import ArgumentParser
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

DOCS = Path(__file__).resolve().parents[1] / "docs"
YEARS = range(1909, 2101, 12)
STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
TRI = ["111","110","101","100","011","010","001","000"]  # bottom first
NAMES = "乾兌離震巽坎艮坤"


def calc(month, hour=7):
    a = 10 + month + 25
    b = a + hour
    i = (b-1) % 6
    lines = TRI[(b-1) % 8] + TRI[(a-1) % 8]
    other = lines[:i] + str(1-int(lines[i])) + lines[i+1:]
    def pair(seq):
        return "".join(NAMES[TRI.index(part)] for part in (seq[3:],seq[:3]))
    def nuclear(seq):
        return pair(seq[1:4]+seq[2:5])
    return [a,b,i+1,lines,other,pair(lines),pair(other),nuclear(lines),nuclear(other)]


def anchors():
    assert calc(8) == [43,50,2,"110101","100101","離兌","離震","坎離","坎艮"]
    pairs = [[m,t] for m in range(1,13) for t in range(1,13)
             if calc(m,t)[5:7] == ["離兌","離震"]]
    assert pairs == [[8,7]]
    return {"candidates":pairs, "eight":calc(8), "nine":calc(9)}


def jdn(y,m,d):
    t=(14-m)//12
    return d+(153*(m+12*t-3)+2)//5+365*(y+4800-t)+(y+4800-t)//4-32083


def gz(j):
    return STEMS[(j+49)%10]+BRANCHES[(j+49)%12]


def date_julian(y,j):
    return str(date(y,1,1)+timedelta(days=j-jdn(y,1,1)))


def liu(path):
    line=path.read_text(encoding="utf-8")
    months=[]
    for year in range(1021,1070,12):
        row=line.split('rowspan="2">'+str(year)+'</td>')[1].split('</tr>')[0]
        fields=re.findall(r'<td>(.*?)</td>',row)
        mmdd, stem=fields[8].split('<br>')
        months.append([year,fields[0],mmdd,stem])
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),rows=months)


def history(months):
    rows=[]
    for y,era,md,stem in months:
        j=jdn(y,*map(int,md.split('-')))
        assert gz(j)==stem and (y-4)%12==9
        rows.append(dict(year=y,jdn_start=j,julian_25=date_julian(y,j+24),
                         day_25=gz(j+24),gregorian_25=str(date.fromordinal(j+24-1721425))))
    # Winter epoch as in B208. Day fractions count from midnight, not JD noon.
    w=2096885+Fraction(4040+4*3867940,10590)
    terms=[w+Fraction(3867940*i,10590*24) for i in [17,18,19]]
    x=rows[1]
    assert x["jdn_start"]==2098601 and gz(2098601)=="甲午"
    assert x["julian_25"]=="1033-09-21" and x["gregorian_25"]=="1033-09-27"
    assert x["day_25"]=="戊午" and terms[1]<2098625<terms[2]
    return dict(years=rows,mean_1033=[[str(t),date_julian(1033,int(t))] for t in terms])


def solar(rows):
    import swisseph as swe
    out=[]
    for r in rows:
        j=r["jdn_start"]+24
        # Sampling noon on an assumed +08 scale, and +/- one entire day.
        assert int(swe.julday(*map(int,r["julian_25"].split('-')),12,swe.JUL_CAL))==j
        values=[round(swe.calc_ut(j-8/24+d,swe.SUN,swe.FLG_MOSEPH)[0][0],5)
                for d in (-1,0,1)]
        out.append([r["year"],values])
    assert [y for y,x in out if x[1]>=195]==[1021,1045]
    assert all(165<v<195 for v in out[1][1])
    return out


def sample(folder):
    files={}
    rows=[]
    for y in YEARS:
        f=folder/f"T{y}c.txt"
        data=f.read_bytes()
        lines=data.decode("utf-8-sig").splitlines()
        assert STEMS[(y-4)%10]+"酉" in lines[0]
        files[str(y)]=dict(url="https://www.hko.gov.hk/tc/gts/time/calendar/text/files/"+f.name,
                           sha256=sha256(data).hexdigest())
        days={}
        terms={}
        for line_no,line in enumerate(lines,1):
            m=re.match(r"(\d+)年(\d+)月(\d+)日\s+(\S+)\s+星期([一二三四五六日])\s*(\S*)",line)
            if not m:
                continue
            d=date(*map(int,m.groups()[:3]))
            assert d==date(y,1,1)+timedelta(days=len(days))
            assert m[5]=="一二三四五六日"[d.weekday()]
            days[d]=(m[4],line_no)
            if m[6]:
                terms[m[6]]=d
        assert len(days)==365 and len(terms)==24
        for dt,(month,no) in days.items():
            if month not in ("八月","閏八月"):
                continue
            t=dt+timedelta(days=24)
            assert days[t][0]=="廿五" and terms["白露"]<t<terms["立冬"] and t!=terms["寒露"]
            track=[dt,t,terms["白露"],terms["寒露"],terms["立冬"]]
            rows.append(dict(year=y,month=month,dates=[str(v) for v in track],
                             lines=[days[v][1] for v in track],solar_month=8 if t<terms["寒露"] else 9))
    return dict(files=files,rows=rows)


def check_sample(group):
    assert sorted(map(int,group["files"]))==list(YEARS)
    rows=group["rows"]
    assert [r["year"] for r in rows if r["month"]=="八月"]==list(YEARS)
    assert [r["year"] for r in rows if r["month"]=="閏八月"]==[1957]
    for row in rows:
        m,t,b,c,d=map(date.fromisoformat,row["dates"])
        assert t-m==timedelta(days=24) and b<t<d and t!=c
        assert row["solar_month"]==(8 if t<c else 9)
    return [[r["year"],r["month"]] for r in rows if r["solar_month"]!=8]


if __name__ == "__main__":
    parser=ArgumentParser()
    parser.add_argument("--solar",action="store_true")
    parser.add_argument("--raw",type=Path)
    parser.add_argument("--liu",type=Path)
    args=parser.parse_args()
    a=json.loads((DOCS/"INCENSE-CHRONOLOGY-AND-MUTUALS-B970.json").read_text(encoding="utf-8"))
    assert anchors()==a["casting"]
    assert history(a["liu"]["rows"])==a["history"]
    assert check_sample(a["hko"])==a["different"]
    if args.liu:
        assert a["liu"]==liu(args.liu)
    if args.raw:
        assert a["hko"]==sample(args.raw)
    if args.solar:
        assert a["solar"]==solar(a["history"]["years"])
    print("B970 PASS 144 pairs, 5 conditional chronologies, 16+1 calendar rows",vars(args))
