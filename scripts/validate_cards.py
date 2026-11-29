import json
from pathlib import Path
from import_cards import validate
data=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))
seen=set()
for card in data["cards"]:
    key=validate(card)
    if key in seen:
        raise ValueError(f"Duplicate: {key}")
    seen.add(key)
print(f"{len(seen)} structurally valid records; source identity not independently verified.")
