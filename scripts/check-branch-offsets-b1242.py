"""B1242: fixed bearing tests on recorded branch sets, not a historical calendar."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
base = runpy.run_path(str(ROOT / 'scripts/check-direction-season-b1218.py'))
RING, DIR = base['RING'], base['DIRECTIONS']


def data(n):
    p, = (ROOT / 'docs').glob(f'*-B{n}.json')
    return json.loads(p.read_bytes())['data']


def delta(g, b):
    return (2*RING.index(b) - 3*DIR.index(g) + 12) % 24 - 12


def generate(mask):
    return {g: ''.join(b for b in RING if delta(g, b) in mask) for g in DIR}


def fit(target):
    # Each observed cell constrains all 12 membership bits for that direction.
    yes = {delta(g, b) for g in target for b in RING if b in target[g]}
    no = {delta(g, b) for g in target for b in RING if b not in target[g]}
    assert len(yes | no) == 24
    radii = []
    for r in range(13):
        predicted = generate(set(range(-r, r+1)))
        if all(predicted[g] == t for g, t in target.items()):
            radii.append(r)
    result = dict(radii=radii, conflicts=sorted(yes & no))
    if not yes & no:
        predicted = generate(yes)
        assert all(predicted[g] == t for g, t in target.items())
        result.update(offsets=sorted(yes), unseen={g: predicted[g] for g in DIR if g not in target})
    return result


def audit():
    assert base['verify']()
    groups = data(1240)['grid']
    records = data(1241)['rows']
    nearest = {g: set(s) for g, s in generate({-1, 0, 1}).items()}
    assert nearest == base['predict'](0, 1)
    output = {}
    for k, grid in groups.items():
        target = {g: row[1] for g, row in grid['cells'].items()}
        output['table_'+k] = fit(target)
    for k in 'nqwa':
        subset = {r[1]: r[3] for r in records if r[0] == k}
        assert len(subset) == 4
        output['example_'+k] = fit(subset)
    return output


if __name__ == '__main__':
    results = audit()
    assert results == data(1242)['fits']
    print('PASS 6 tables, 4 example sets, 13 radii and 24 signed offsets per set')
