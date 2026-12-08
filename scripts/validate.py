#!/usr/bin/env python3
"""Check the data for errors. Exits non-zero if any check fails.

  python3 scripts/validate.py

Checks:
  1. Every record has the required fields, with the right types.
  2. Identifiers are unique (charity number `n`, parish `id`).
  3. Every point lies inside Greater London.
  4. Every point lies inside the borough its record names, apart from the
     known exceptions listed below (each one needs a reason).
  5. Every borough named in a record exists in data/boroughs.geojson.

Standard library only.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Records whose point falls in a different borough from the one they name.
# Each is a real discrepancy to look into, not a validator bug: either the
# coordinates or the borough field may be wrong. Remove an entry once fixed.
KNOWN_BOROUGH_MISMATCHES = {
    "1163185": "St John the Evangelist, Kensal Green: named Westminster, point in Brent",
    "RC017": "St Joseph: named Camden, point in Islington",
    "RC198": "Our Lady Help of Christians: named Greenwich, point in Bromley",
}

REQUIRED = {
    "churches.json": {
        "n": str, "name": str, "borough": str, "postcode": str,
        "lat": float, "lon": float, "income": int, "spend": int,
    },
    "catholic_parishes.json": {
        # No postcode here: Eastern Catholic parishes located from GCatholic
        # (e.g. RC333) have coordinates but no street address.
        "id": str, "name": str, "borough": str,
        "lat": float, "lon": float, "source_url": str,
    },
}
ID_FIELD = {"churches.json": "n", "catholic_parishes.json": "id"}

errors = []


def fail(msg):
    errors.append(msg)


def inside_ring(x, y, ring):
    c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def borough_at(lon, lat, boroughs):
    for name, polys in boroughs:
        for p in polys:
            if inside_ring(lon, lat, p[0]) and not any(inside_ring(lon, lat, h) for h in p[1:]):
                return name
    return None


def main():
    geo = json.loads((DATA / "boroughs.geojson").read_text(encoding="utf-8"))
    boroughs = []
    for f in geo["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        boroughs.append((f["properties"]["name"], polys))
    names = {b for b, _ in boroughs}
    if len(names) != 33:
        fail(f"boroughs.geojson: expected 33 London boroughs (incl. City), found {len(names)}")

    seen_mismatch = set()
    for fname, fields in REQUIRED.items():
        rows = json.loads((DATA / fname).read_text(encoding="utf-8"))
        idf = ID_FIELD[fname]
        ids = set()
        for i, r in enumerate(rows):
            rid = r.get(idf, f"row {i}")
            for k, t in fields.items():
                v = r.get(k)
                ok = isinstance(v, t) and not isinstance(v, bool) or (t is float and isinstance(v, int) and not isinstance(v, bool))
                if not ok:
                    fail(f"{fname} {rid}: field '{k}' should be {t.__name__}, got {v!r}")
            if rid in ids:
                fail(f"{fname}: duplicate {idf} {rid}")
            ids.add(rid)
            if r.get("borough") not in names:
                fail(f"{fname} {rid}: borough {r.get('borough')!r} is not in boroughs.geojson")
            lat, lon = r.get("lat"), r.get("lon")
            if not (isinstance(lat, (int, float)) and isinstance(lon, (int, float))):
                continue
            where = borough_at(lon, lat, boroughs)
            if where is None:
                fail(f"{fname} {rid} ({r.get('name')}): point {lat},{lon} is outside Greater London")
            elif where != r.get("borough"):
                if rid in KNOWN_BOROUGH_MISMATCHES:
                    seen_mismatch.add(rid)
                else:
                    fail(f"{fname} {rid} ({r.get('name')}): named {r.get('borough')}, point is in {where}")
        print(f"{fname}: {len(rows)} records checked")

    for rid in set(KNOWN_BOROUGH_MISMATCHES) - seen_mismatch:
        fail(f"Known mismatch {rid} no longer occurs: remove it from KNOWN_BOROUGH_MISMATCHES")

    if KNOWN_BOROUGH_MISMATCHES:
        print(f"{len(seen_mismatch)} known borough mismatch(es) still to investigate")
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
