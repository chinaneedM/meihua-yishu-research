"""Verify only the seven earlier audit fields used in the B1209 checkpoint."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

BASE = 'aca784468770c3e8309a1ee58ed3043109f00b63'
ROOT = Path(__file__).resolve().parent.parent
READER = ROOT / 'scripts/month-input-evidence.py'
# These labels identify roles in the earlier records. They are not new transcriptions.
FIELDS = [
    ('206', '/reads/3/scope', ['香港日期口径', '未读取精确交节时刻']),
    ('206', '/calendarComparison/scope', ['排除交节当日', '假定四土月优先', '民用初一整日']),
    ('206', '/crossTradition/liuren/finding', ['中气换将', '节换月建为候选']),
    ('651', '/summary', ['体旺受克', '数量不替代旺衰']),
    ('652', '/summary', ['季夏六月', '四季十八日', '四季之月']),
    ('977', '/summary', ['六月二日属追记']),
    ('1104', '/summary', ['六月廿二', '立秋七月节', '九天后才换七月']),
]
PINS = {
    "206": [
        "SEASON-SEMANTICS-AND-MONTH-BOUNDARY-B206.json",
        "f67f3245dba71b7e27aee6fa7e4855dddd84296363883fabe6f334b7a3f640c8"
    ],
    "651": [
        "SEASON-RELATION-STRENGTH-CLAUSE-AUDIT-B651.json",
        "1b3c642dded61b3f6e4b4aa24f892a41cd17da0b8e5552ceb3671ca0dea6f7e6"
    ],
    "652": [
        "SEASONAL-STATE-AND-PARTY-COLLATION-B652.json",
        "577830ebaf33cb2f9a8e8974005a0f15f6c15a34beb5bfe50c9a07a302888511"
    ],
    "977": [
        "YEAR-READING-AND-MONTH-ROLES-B977.json",
        "41de98605c245e572ca29b6fa7758f5847d20b0753a3799630cf110c8000bb4c"
    ],
    "1104": [
        "SIXTH-MONTH-AND-SEVENTH-MONTH-JIE-B1104.json",
        "3a0006d29ae15fa98ad1bc388f54aee5b3c73d3c996364f96a63fd8219ff2f63"
    ]
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(batch, pointer, terms, expected):
    files = list((ROOT / 'docs').glob('*-B' + batch + '.json'))
    require(len(files) == 1, 'audit count')
    file = files[0]
    raw = file.read_bytes()
    require([file.name, hashlib.sha256(raw).hexdigest()] == expected, 'audit identity')
    field = json.loads(raw)
    for part in pointer[1:].split('/'):
        field = field[int(part)] if isinstance(field, list) else field[part]
    require(all(term in field for term in terms), 'missing condition')
    cmd = [sys.executable, str(READER), batch, pointer, '--remaining']
    result = subprocess.run(cmd + ['2048'], capture_output=True)
    require(result.returncode == 0 and not result.stderr, 'reader failure')
    packet = json.loads(result.stdout)
    require(packet == dict(audit=file.name, sha256=expected[1], field=pointer, text=field),
            'field mismatch')
    size = len(result.stdout)
    require(size <= 2048, 'size overflow')
    short = subprocess.run(cmd + [str(size - 1)], capture_output=True)
    require(short.returncode == 3 and not short.stdout and not short.stderr, 'partial field')


if __name__ == '__main__':
    for number, key, terms in FIELDS:
        try:
            verify(number, key, terms, PINS[number])
        except (ValueError, KeyError, TypeError, IndexError, OSError) as error:
            sys.exit('FAIL B' + number + ' ' + key + ' ' + type(error).__name__)
    print('PASS 7 fields, 7 short-budget refusals. No new facsimile review.')
