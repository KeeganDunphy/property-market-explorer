import json, math
from pathlib import Path

p = Path(__file__).resolve().parent
r = json.loads((p / "reports/results.json").read_text())
d = json.loads((p / "web-data.json").read_text())
assert all(r.get("checks", {"ok": True}).values()), "A data or split check failed"
assert d["rows"], "No browser evidence rows"
assert len(d["rows"]) == 414
assert sum(x["transactions"] for x in r["groups"]) == 414
print("Evidence checks passed")
