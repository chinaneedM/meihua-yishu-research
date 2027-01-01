"""Select a short, verbatim audit field without printing an oversized response."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'docs'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('batch', choices=['206', '651', '652', '977', '1104'])
parser.add_argument('pointer', help='nonempty JSON Pointer, for example /summary')
parser.add_argument('--remaining', type=int, required=True,
                    help='remaining regular chat bytes, after other receipts')
args = parser.parse_args()
if not 0 < args.remaining <= 2048 or not args.pointer.startswith('/'):
    sys.exit(2)
paths = list(ROOT.glob('*-B' + args.batch + '.json'))
if len(paths) != 1:
    sys.exit(2)
raw = paths[0].read_bytes()
value = json.loads(raw)
try:
    for part in args.pointer[1:].split('/'):
        key = part.replace('~1', '/').replace('~0', '~')
        if isinstance(value, list) and key.isascii() and key.isdecimal() and str(int(key)) == key:
            value = value[int(key)]
        elif isinstance(value, dict):
            value = value[key]
        else:
            sys.exit(2)
except (KeyError, IndexError, ValueError):
    sys.exit(2)
if not isinstance(value, str) or not value.strip():
    sys.exit(2)
packet = {'audit': paths[0].name, 'sha256': hashlib.sha256(raw).hexdigest(),
          'field': args.pointer, 'text': value}
encoded = (json.dumps(packet, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf8')
if len(encoded) > args.remaining:
    sys.exit(3)
sys.stdout.buffer.write(encoded)
