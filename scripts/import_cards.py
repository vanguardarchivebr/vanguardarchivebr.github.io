"""Import an authorized card data export; no scraping or network requests."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse

HOSTS = {"en.cf-vanguard.com", "cf-vanguard.com"}
def official(url):
    u = urlparse(url or "")
    return u.scheme == "https" and u.hostname in HOSTS

def validate(c):
    for field in ("code", "name", "language", "edition", "format", "source"):
        if not isinstance(c.get(field), str) or not c[field].strip():
            raise ValueError("Missing field: " + field)
    if c["language"] not in ("EN", "JP"):
        raise ValueError("Unsupported language")
    if not official(c["source"]):
        raise ValueError("Nonofficial source")
    if c.get("verified") is not True:
        raise ValueError("Identity not verified")
    if c.get("imageVerified") is True and not official(c.get("image")):
        raise ValueError("Invalid image source")
    for field in ("grade", "power", "shield", "critical"):
        value = c.get(field)
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("Invalid numeric field: " + field)
    return tuple(c[f].strip() for f in ("code", "language", "edition"))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", type=Path)
    p.add_argument("--catalog", type=Path, default=Path("community/catalog.json"))
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    if payload.get("schemaVersion") != 1 or payload.get("authorizedExport") is not True:
        raise ValueError("Expected authorized schemaVersion 1 export")
    incoming = payload["cards"]
    old = json.loads(args.catalog.read_text(encoding="utf-8"))
    records = {}
    for c in incoming:
        k = validate(c)
        if k in records and records[k] != c:
            raise ValueError("Conflicting duplicate: " + str(k))
        records[k] = c
    if not records:
        raise ValueError("Empty import rejected")
    # Existing records are retained; new verified export replaces matching identities.
    merged = {validate(c): c for c in old["cards"]}
    pending_path = args.catalog.with_name("catalog-pending.json")
    if pending_path.exists():
        pending = json.loads(pending_path.read_text(encoding="utf-8"))["cards"]
        pending_keys = {tuple(c[f].strip() for f in ("code", "language", "edition")) for c in pending}
        if pending_keys.intersection(records):
            raise ValueError("Remove audited candidates from pending in the same editorial commit before importing")
    merged.update(records)
    result = dict(old, cards=sorted(merged.values(), key=lambda c: (c["language"], c["code"], c["edition"])))
    report = {"input": len(incoming), "unique": len(records), "previous": len(old["cards"]), "result": len(merged), "applied": args.apply}
    print(json.dumps(report))
    if args.apply:
        tmp = args.catalog.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        tmp.replace(args.catalog)

if __name__ == "__main__":
    main()
