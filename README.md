# 5000 London Churches and London Data

An interactive map of 5,090 churches in Greater London, set on top of public data
about the people who live around them: faith, deprivation, language, population
growth, transport, schools, house prices and crime, ward by ward (684 wards in
33 boroughs). It includes the Church Presence Gap Index, which ranks wards by how
far church presence falls short of local need.

**Live site:** https://freddylaw17.github.io/london-churches-and-data/

The page's About view ("How this ran") explains the method, every source and its
date, and the caveats.

## The data

The source of truth is the JSON in [`data/`](data/). Each file can be downloaded
and used on its own.

| File | Contents |
|---|---|
| `churches.json` | 5,090 churches, 91 fields: name, denomination, borough, ward, address, coordinates and how they were found (`location_basis`), contacts, service times, languages, finances and five-year history (for registered charities), sources. `n` is the id: the charity number for registered charities, `OS…` for OpenStreetMap, `RC…` for Catholic parishes. |
| `attendance_estimates.json` | Estimated Sunday attendance with a low–high range and its basis, keyed by `n`. |
| `donation_history.json` | Donation and reserves trends, keyed by `n`. |
| `wards.json` | 684 wards with all ward statistics shown on the map. |
| `ward_boundaries.geojson` | Ward boundaries (2024 wards, `ward24_code`). |
| `boroughs.geojson` | The 33 London boroughs (incl. the City). |
| `ward_languages.json` | Main languages by ward (Census 2021). |
| `about.json` | The About page text. |
| `known_issues.json` | Churches whose point lies outside the borough or ward their record names: open questions, see below. |

Made from those by `scripts/build.py` (do not edit by hand):

| File | Contents |
|---|---|
| `churches.csv` | `churches.json` as one flat table (lists joined with `; `, nested values as JSON). |
| `church_finances.csv` | One row per charity per financial year (`n`, `name`, `fy`, `income`, `spend`). |
| `wards.csv` | `wards.json` as a table. |
| `churches_points.geojson` | Every church as a point, for QGIS, kepler.gl and similar. |
| `js/*.js` | The same JSON wrapped as `const NAME=…;`, which is what the page loads. |

Further map layers live at the repository root because the page loads them from
there: `layers.json` (schools, TfL, Opportunity Areas and others), `streets.json`
(street names, OS Open Roads), `osbase/` (OS Open Zoomstack vector tiles for the
base map), and the add-on scripts `ur7.js`, `act8.js`, `dots8.js`, `bar9.js`,
`sg9.js`.

**Licence:** data under the Open Database License 1.0 ([`data/LICENSE.md`](data/LICENSE.md)),
because part of it comes from OpenStreetMap; code under MIT ([`LICENSE`](LICENSE)).
Sources and their notices: [`NOTICE.md`](NOTICE.md). Citation: [`CITATION.cff`](CITATION.cff).

## Running it locally

Serve the folder over HTTP (opening `index.html` as a file will not load the base map):

```sh
python3 -m http.server 8000
# then open http://localhost:8000
```

## Changing the data

1. Edit the JSON in `data/`.
2. Run `python3 scripts/build.py` to regenerate the CSV, GeoJSON and `data/js/` copies.
3. Run `python3 scripts/validate.py` to check the data.

Both scripts use only the Python standard library. GitHub Actions runs both on
every push and pull request, and checks that every file the page loads exists.

`validate.py` checks required fields and types, unique ids, that every point is
inside Greater London, that every named borough and ward exists, and that every
point lies inside the borough and the ward its record names. 117 points fall in a
different borough from the one named, and 19 in a different ward; they are listed
in `data/known_issues.json`. Most are churches whose map point is the worship
address while the address and borough fields still give the registered office.
Fixing one and running `python3 scripts/validate.py --update-known` takes it off
the list.

## Known limits

- 1,689 churches give no public address (often a private home); they are shown at
  the centre of their ward.
- Roman Catholic parishes have no money figures: each diocese files one set of
  accounts for all its parishes.
- National bodies report UK-wide figures, not London-only ones; the `scope` field
  says so.
- Attendance figures are estimates with ranges, not counts.
- Contact details and service times were correct when collected and will drift.
  Corrections are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md).
