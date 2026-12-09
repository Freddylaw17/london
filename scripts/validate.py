#!/usr/bin/env python3
"""Check the data for errors. Exits non-zero if any check fails.

  python3 scripts/validate.py                 run every check
  python3 scripts/validate.py --update-known  rewrite data/known_issues.json
                                              from the mismatches found now

Checks:
  1. Every church has the required fields, with the right types, and a
     unique id `n`.
  2. Every point lies inside Greater London (data/boroughs.geojson).
  3. Every borough and ward a church names exists; wards.json and
     ward_boundaries.geojson describe the same 684 wards; every key in
     attendance_estimates.json is a church id.
  4. Every point lies inside the borough (`borough`) and the ward (`wc`) its
     record names. Mismatches already known are listed, with the reason to
     look into each, in data/known_issues.json. A new mismatch fails the
     check, and so does a listed one that no longer occurs, so the list
     stays exact.

Standard library only.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
KNOWN = DATA / "known_issues.json"

REQUIRED = {
    "n": str, "name": str, "borough": str, "lat": float, "lon": float,
    "wc": str, "wn": str, "src": str, "location_basis": str,
}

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


def polygons(geometry):
    return [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]


def inside(lon, lat, polys):
    return any(
        inside_ring(lon, lat, p[0]) and not any(inside_ring(lon, lat, h) for h in p[1:])
        for p in polys
    )


def locate(lon, lat, areas):
    for key, polys in areas.items():
        if inside(lon, lat, polys):
            return key
    return None


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def main():
    update = "--update-known" in sys.argv

    boroughs = {f["properties"]["name"]: polygons(f["geometry"]) for f in load("boroughs.geojson")["features"]}
    if len(boroughs) != 33:
        fail(f"boroughs.geojson: expected 33 London boroughs (incl. City), found {len(boroughs)}")

    ward_shapes = {f["properties"]["ward24_code"]: polygons(f["geometry"]) for f in load("ward_boundaries.geojson")["features"]}
    wards = load("wards.json")
    ward_codes = [w["c"] for w in wards]
    if len(set(ward_codes)) != len(ward_codes):
        fail("wards.json: duplicate ward codes")
    if set(ward_codes) != set(ward_shapes):
        fail("wards.json and ward_boundaries.geojson list different wards: "
             + ", ".join(sorted(set(ward_codes) ^ set(ward_shapes))[:10]))
    for w in wards:
        if w.get("b") not in boroughs:
            fail(f"wards.json {w['c']}: borough {w.get('b')!r} is not in boroughs.geojson")

    churches = load("churches.json")
    ids = set()
    found = {"borough": {}, "ward": {}}
    for i, r in enumerate(churches):
        rid = r.get("n", f"row {i}")
        for k, t in REQUIRED.items():
            v = r.get(k)
            ok = (isinstance(v, t) or (t is float and isinstance(v, int))) and not isinstance(v, bool)
            if not ok:
                fail(f"churches.json {rid}: field '{k}' should be {t.__name__}, got {v!r}")
        if rid in ids:
            fail(f"churches.json: duplicate id {rid}")
        ids.add(rid)
        if r.get("borough") not in boroughs:
            fail(f"churches.json {rid}: borough {r.get('borough')!r} is not in boroughs.geojson")
        if r.get("wc") not in ward_shapes:
            fail(f"churches.json {rid}: ward {r.get('wc')!r} is not in ward_boundaries.geojson")
            continue
        lat, lon = r.get("lat"), r.get("lon")
        if not (isinstance(lat, (int, float)) and isinstance(lon, (int, float))):
            continue
        where = locate(lon, lat, boroughs)
        if where is None:
            fail(f"churches.json {rid} ({r.get('name')}): point {lat},{lon} is outside Greater London")
            continue
        if where != r["borough"]:
            found["borough"][rid] = {
                "name": r["name"], "named": r["borough"], "point_in": where,
                "address": r.get("address") or "", "location_basis": r["location_basis"],
            }
        if not inside(lon, lat, ward_shapes[r["wc"]]):
            found["ward"][rid] = {
                "name": r["name"], "named": f"{r['wn']} ({r['wc']})",
                "point_in": locate(lon, lat, ward_shapes) or "no ward (on a boundary or in a gap)",
                "location_basis": r["location_basis"],
            }
    print(f"churches.json: {len(churches)} records checked")

    extra = set(load("attendance_estimates.json")) - ids
    if extra:
        fail(f"attendance_estimates.json: {len(extra)} key(s) are not church ids, e.g. {sorted(extra)[:5]}")

    if update:
        doc = {
            "about": "Points that fall outside the borough or ward their record names. "
                     "Each is a real discrepancy to look into: the point, or the borough/ward "
                     "field, may be wrong. Regenerate with: python3 scripts/validate.py --update-known",
            "borough": dict(sorted(found["borough"].items())),
            "ward": dict(sorted(found["ward"].items())),
        }
        KNOWN.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote data/known_issues.json ({len(found['borough'])} borough, {len(found['ward'])} ward)")
    else:
        known = json.loads(KNOWN.read_text(encoding="utf-8")) if KNOWN.exists() else {"borough": {}, "ward": {}}
        for kind in ("borough", "ward"):
            for rid in sorted(set(found[kind]) - set(known.get(kind, {}))):
                f = found[kind][rid]
                fail(f"churches.json {rid} ({f['name']}): {kind} named {f['named']}, point is in {f['point_in']}")
            for rid in sorted(set(known.get(kind, {})) - set(found[kind])):
                fail(f"{kind} mismatch {rid} is fixed: run python3 scripts/validate.py --update-known")
            print(f"{len(set(found[kind]) & set(known.get(kind, {})))} known {kind} mismatch(es) still to investigate")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
