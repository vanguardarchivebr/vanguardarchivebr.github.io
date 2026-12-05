import json
from pathlib import Path
from import_cards import validate, official

def audit(published, pending):
    seen = set()
    for card in published:
        key = validate(card)
        if key in seen:
            raise ValueError(f"Duplicate: {key}")
        seen.add(key)
    for card in pending:
        if card.get("verified") is not False or card.get("imageVerified") is not False:
            raise ValueError("Pending record must not be verified")
        for field in ("code", "name", "language", "edition", "format", "source"):
            if not isinstance(card.get(field), str) or not card[field].strip():
                raise ValueError("Missing pending field: " + field)
        if card["language"] not in ("EN", "JP") or not official(card["source"]):
            raise ValueError("Invalid pending source or language")
        key = tuple(card[f].strip() for f in ("code", "language", "edition"))
        if key in seen:
            raise ValueError(f"Duplicate or overlapping record: {key}")
        seen.add(key)
    return len(published), len(pending)

if __name__ == "__main__":
    def load(path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("schemaVersion") != 1 or not isinstance(data.get("cards"), list):
            raise ValueError("Invalid catalog schema")
        return data["cards"]
    approved, pending = audit(load("community/catalog.json"), load("community/catalog-pending.json"))
    print(f"{approved} approved, {pending} pending; structural validation only.")
