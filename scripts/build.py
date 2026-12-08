#!/usr/bin/env python3
"""Build the CSV and GeoJSON copies of the data from the JSON source files.

The JSON files in data/ are the source of truth: the map reads them directly.
This script writes flat copies for spreadsheets and GIS tools:

  data/churches.csv                one row per charity
  data/church_finances.csv         one row per charity per financial year
  data/catholic_parishes.csv       one row per Roman Catholic parish
  data/churches.geojson            every charity and parish as a point

Run it after editing any JSON file:  python3 scripts/build.py
It uses only the Python standard library and its output is deterministic,
so CI can check that the committed copies match the JSON.
"""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)


def cell(value):
    """Flatten one JSON value into a CSV cell."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return "; ".join(str(v) for v in value)
    return value


def to_csv(rows, columns):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for r in rows:
        w.writerow([cell(r.get(c)) for c in columns])
    return buf.getvalue()


def columns_of(rows, drop=()):
    """Every key that appears in any row, in first-seen order."""
    cols = []
    for r in rows:
        for k in r:
            if k not in cols and k not in drop:
                cols.append(k)
    return cols


def build():
    churches = load("churches.json")
    parishes = load("catholic_parishes.json")
    out = {}

    out["churches.csv"] = to_csv(churches, columns_of(churches, drop=("history",)))

    fin = [
        {"n": c["n"], "name": c["name"], **h}
        for c in churches
        for h in c.get("history", [])
    ]
    out["church_finances.csv"] = to_csv(fin, ["n", "name", "fy", "income", "spend"])

    out["catholic_parishes.csv"] = to_csv(parishes, columns_of(parishes))

    features = []
    for c in churches:
        props = {k: v for k, v in c.items() if k not in ("lat", "lon", "history")}
        props["dataset"] = "charity"
        features.append(point(c, props))
    for p in parishes:
        props = {k: v for k, v in p.items() if k not in ("lat", "lon")}
        props["dataset"] = "catholic_parish"
        features.append(point(p, props))
    out["churches.geojson"] = (
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False)
        + "\n"
    )
    return out


def point(r, props):
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
        "properties": props,
    }


def main():
    check = "--check" in sys.argv
    stale = []
    for name, text in build().items():
        path = DATA / name
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
        else:
            path.write_text(text, encoding="utf-8")
            print(f"wrote data/{name}")
    if check:
        if stale:
            print("Out of date (run python3 scripts/build.py): " + ", ".join(stale))
            sys.exit(1)
        print("Derived files are up to date.")


if __name__ == "__main__":
    main()
