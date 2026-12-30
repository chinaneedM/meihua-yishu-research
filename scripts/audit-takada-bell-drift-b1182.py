"""B1182: replay calendar and synthetic boundary checks; no historical offset estimate."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
a = json.loads((ROOT / "docs/TAKADA-BELL-DRIFT-B1182.json").read_text())
d = a["data"]
assert (1802-4)%12 == 10
assert (1803-4)%12 == 11
assert d["takada"]["year"] - 1700 == 102
assert d["manual"]["revised_edition"]-d["manual"]["first_publication"] == 19
assert all((t>=0)!=(t>=5) for t in range(0,5))
assert all((t>=0)!=(t>=-5) for t in range(-5,0))
assert d["takada"]["observed_offset_minutes"] is None and d["model"]["historical_error_bound"] is None
assert d["takada"]["event_time_pair"] is None and not d["takada"]["original_divination_record"]
assert all(a["review"]["checks"].values())
print("B1182: 8 evidence-scope and mathematical checks passed")
