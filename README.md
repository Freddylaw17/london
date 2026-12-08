# The London Church Index

An interactive map and table of London's churches: 1,009 church charities with
their finances from the Charity Commission register, and 334 Roman Catholic
parishes, across the 33 London boroughs.

**Live site:** https://freddylaw17.github.io/london-churches-and-data/

## The data

Everything the map shows is in [`data/`](data/) and can be downloaded on its own.

| File | Contents |
|---|---|
| `churches.json` | 1,009 church charities: name, denomination, heritage, borough, address, coordinates, contacts, service times, languages, latest income and spending, income and spending breakdown, reserves, staff, five years of history, register link. **Source of truth.** |
| `catholic_parishes.json` | 334 Roman Catholic parishes: diocese, deanery, address, coordinates, clergy, Mass times, source link. **Source of truth.** |
| `boroughs.geojson` | Boundaries of the 33 London boroughs (incl. the City). |
| `meta.json` | The "How this ran" text shown on the About page, including method and caveats. |
| `churches.csv` | `churches.json` as a flat table (lists joined with `; `). |
| `church_finances.csv` | One row per charity per financial year (`n`, `fy`, `income`, `spend`). |
| `catholic_parishes.csv` | `catholic_parishes.json` as a flat table. |
| `churches.geojson` | All 1,343 charities and parishes as points, for QGIS, kepler.gl and similar. |

The charity number `n` links a row to its Charity Commission entry
(`register_url`). Money is in whole pounds, for the financial year ending `fy_end`.

**Licence:** the data is CC BY 4.0 ([`data/LICENSE.md`](data/LICENSE.md)); the code is
MIT ([`LICENSE`](LICENSE)). Third-party sources and their terms are in
[`NOTICE.md`](NOTICE.md). Citation details are in [`CITATION.cff`](CITATION.cff).

## Running it locally

The page loads its data with `fetch`, so it must be served over HTTP, not opened
as a file:

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

## Changing the data

1. Edit `data/churches.json` or `data/catholic_parishes.json`.
2. Run `python3 scripts/build.py` to regenerate the CSV and GeoJSON copies.
3. Run `python3 scripts/validate.py` to check the data.

Both scripts use only the Python standard library. GitHub Actions runs both on
every push and pull request.

`validate.py` checks required fields and types, unique identifiers, that every
point is inside Greater London, and that every point is inside the borough its
record names. Three records currently fail that last check and are listed as
known exceptions in the script, to be looked into.

## Known limits

- Roman Catholic parishes are not ranked by money: each diocese files one set of
  accounts for all its parishes.
- National bodies (for example The Salvation Army) report UK-wide figures, not
  London-only ones; the `scope` and `remark` fields say so.
- Contact details and service times were correct when collected and will drift.
  Corrections are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md).
