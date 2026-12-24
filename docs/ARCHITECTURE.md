# GeoMeasure

```mermaid
flowchart LR
  A[USGS survey ZIPs] --> B[Verify MD5 and metadata]
  B --> C[Common grid and masks]
  C --> D[Raw volume budget]
  D --> E[Versioned local run]
  E --> F[Offline HTML]
  F --> G[Qt desktop]
  G --> J[SQLite section notes]
  H --> K[Browser section notes]
  G --> L[SQLite review areas]
  H --> M[Browser review areas]
  F --> H[Local browser]
  B --> I[Block incompatible data]
```

1. [Bootstrap](../scripts/bootstrap.ps1) scopes tool storage. [Fetch](../scripts/fetch.ps1) requests only the catalog and survey archives. It runs separately from launch.
2. [Pilot](../src/pilot.py) checks ZIP layout, metadata and grid. It reads a window from each GeoTIFF in memory. Each December cell group must have four valid elevations. Signed difference is later minus earlier. Positive and negative contributions are integrated separately with 0.25 m² weights. No statistical inference occurs.
3. The pilot stages a new run, reopens rasters and renames the folder. Its ID includes code and source hashes. Existing output hashes are checked. A failed run cannot replace an earlier folder. Interrupted work may leave an unpublished partial folder.
4. [Desktop and renderer](../src/app.py) prepare the view in a local worker. Qt uses an off-the-record WebEngine profile. The [browser interface](../web/index.html) includes the same layers, section, report and Help. The saved HTML contains the sample arrays, which should be treated as survey data. [Desktop reviews](../src/reviews.py) use a transaction, foreign keys and a version check in SQLite. The (pair, rev) primary key preserves the author, UTC timestamp, selected section, observation and undo history. Browser reviews use local storage and Web Locks. The latest 50 entries are displayed. Neither store grants operational approval. [Review areas](../src/areas.py) use a second database, so version 0.2.0 still opens the notes after a rollback. Each save or undo appends the whole outline with its author, reason and UTC timestamp. Corners are whole grid lines, 40 at most, and an outline may not touch itself. The page measures the area from the same rounded cell differences as the saved raster. Independent checkpoint adjustment and a server API remain pending.
5. [Windows entry point](../packaging/windows/Entry.cs) starts the adjacent runtime and handles installer staging. The installer requires its sibling TerraMetricsAI folder. No server, external tile requests or cloud services are part of this build.

## Output dictionary

The current storage format is files. The types below describe the intended relational interpretation. The separate SQLite notes store uses schema version 1.

| File | Key and fields | Check |
|---|---|---|
| sources.json | asset_id TEXT unique, date DATE, surface_kind TEXT, vertical_datum TEXT, sha256 TEXT, CRS and scale | Exact metadata and MD5 before selection |
| alignment.json | survey_pair_id TEXT primary key, transform, cell_m2 REAL positive, control_set and checkpoint_set nullable TEXT | No fitted control or holdout set available |
| earlier.tif, later.tif, difference.tif | pair tag, Float32 metres | Reopened on the exact projected grid |
| coverage.tif | pair tag, Byte valid mask | Recount valid cells |
| volume_budget.csv | pair key, valid_area_m2, excluded_area_m2, cut_m3, fill_m3 REAL nonnegative, net_m3 REAL signed, gross_m3 REAL nonnegative | Net equals fill minus cut |
| section.csv | pair key, easting and northing m, earlier/later/change m nullable for missing data | Fixed row 256, 512 centres |
| summary.json | id TEXT, interval95_m3 nullable pair of REAL | Null pending independent residuals |
| manifest.json | id, input and output SHA-256, code and stage | Rehash on replay |

A base_method TEXT value is inapplicable to an inter-survey difference. No pile inventory exists. Pending outputs require independent checkpoint IDs with signed XYZ residuals in metres, uncertainty components in m³ keyed by pair and reviewed polygon revisions keyed by toe ID and revision in EPSG:26910. Missing inputs are listed in [acceptance](acceptance.md).

`runtime/areas.sqlite` has one table, `areas`, with pair, rev, points, author, reason, action and stamp. The exported area file adds the budget columns of volume_budget.csv and an outline_epsg26910 polygon.

src/scheme.py passes a live Windows light or dark change to the open desktop page.
