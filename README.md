# GeoMeasure

Compare two elevation surveys to see where the ground surface rose or fell, and how much material the change represents.

![Version](https://img.shields.io/badge/version-0.2.1-FF973D) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-1458C8) ![Python](https://img.shields.io/badge/python-3.11.9-1458C8) ![Data](https://img.shields.io/badge/data-real%20USGS%20surveys-09254A) ![Works offline](https://img.shields.io/badge/works-offline-09254A)

![GeoMeasure showing elevation change near Oso, Washington, with volumes and a cross-section](docs/images/overview.png)

> [!NOTE]
> This is a research preview. The repository holds the source code, tests and documentation. There is no app download yet. The volumes are raw estimates, not a certified earthwork quantity.

[Demo](#demo) · [Features](#features) · [Screenshots](#screenshots) · [Results](#results) · [Proof](#proof) · [Architecture](#architecture) · [Get started](#get-started) · [Limits](#limits) · [Credits](#credits)

## Demo

![Animated preview of GeoMeasure running on three datasets, at double speed](demo/preview.gif)

**[Download the full video](https://github.com/Funkevi/geomeasure/raw/main/demo/geomeasure-demo.mp4)** (mp4, 5:00, 11 MB, no sound) or see [all 17 screenshots](demo/README.md).

| Place | Data | Cut | Fill | Net |
|---|---|---:|---:|---:|
| Oso, Washington | USGS aerial surveys, November and December 2014. The app's own site | 39,050 m³ | 17,568 m³ | −21,482 m³ |
| Nauset Light Beach, Massachusetts | USGS drone surveys, 14 and 20 September 2023, around Hurricane Lee | 3,189 m³ | 459 m³ | −2,731 m³ |
| Whiskeytown Lake, California | USGS aerial surveys, December 2018 and June 2019 | 114,529 m³ | 2,340 m³ | −112,189 m³ |

The surveys show visible surfaces, so trees and cars count as ground. At Whiskeytown most of the loss is a stand of trees that was gone by June.

The app is built for one fixed sample. The other places ran in separate copies with the sample settings changed and the calculations left as they are.

## Features

- **A clear change map.** Orange is lower than before, blue is higher, white is no change.
- **Volumes at a glance.** Cut, fill, net and gross volume, with the valid and excluded area beside them.
- **Cross-sections.** Move a line across the map and compare both surveys along it.
- **Measure your own area.** Mark part of the map, move its corners with the mouse or keyboard, and see its cut and fill.
- **Notes and areas with history.** Every save and undo keeps the earlier version, the author and the reason.
- **It refuses bad input.** Surveys with a missing height reference or a suspicious scale are rejected, not silently used.

## Screenshots

| Measure part of the map | Dark theme |
|---|---|
| ![A four-corner review area on the change map with its own volumes](docs/images/area.png) | ![The change map and a cross-section in the dark theme](docs/images/results.png) |
| This outline has 162.38 m³ cut and 3,220.86 m³ fill. The full result stays the same. | The same survey with the section moved to row 210. |

| One survey on its own | Survey details |
|---|---|
| ![The November elevation map](docs/images/analysis.png) | ![Survey details window listing dates, units and rejected surveys](docs/images/input.png) |
| Elevations on 1 November 2014, on a scale from 70 m to 103 m. | Dates, units, height reference and why two other surveys were rejected. |

More: [section notes](docs/images/notes.png) · [export window](docs/images/export.png) · [small screen](docs/images/mobile.png) · [200% zoom](docs/images/zoom.png)

## Results

A 256 m square near Oso, Washington, from 1 November to 1 December 2014:

| Measure | Value |
|---|---:|
| Cut (surface got lower) | 39,049.94 m³ |
| Fill (surface got higher) | 17,567.59 m³ |
| **Net change** | **−21,482.35 m³** |
| Gross change | 56,617.53 m³ |
| Area with data in both surveys | 65,536 of 65,536 m² |

Both surveys were made after the March 2014 landslide, so this is not the volume of the slide.

**A correction that was tested and rejected.** The two surveys may not line up perfectly. An automatic alignment was fitted on 22 patches of ground and tested on 39 separate ones. It made the difference worse, from 5.30 m to 6.69 m, so it was not applied. [Details](docs/VALIDATION.md#registration-decision)

## Proof

These checks run on the real USGS surveys, not on made-up data.

| Claim | Evidence | Last run |
|---|---|---|
| The input is the published USGS data | Both survey files match the MD5 checksums published by USGS | 25 Dec 2026 |
| The change map is right | A second, separate file reader recalculated every cell. The largest difference was 0.0000038 m | 25 Dec 2026 |
| The volumes are right | Adding up 512 rows from the original files gives the same four volumes to within about 0.0001 m³ | 25 Dec 2026 |
| Area measurement is right | 408 test outlines were compared with GDAL. The volumes matched, apart from cells centred exactly on an outline's edge | 25 Dec 2026 |
| Exports are complete | All 1,536 values exported for one section match the saved maps | 25 Dec 2026 |
| Missing input is handled | With one survey withheld, the app explains the problem and leaves saved results alone | 25 Dec 2026 |
| Text is readable | Lowest text contrast is 5.23:1. The WCAG AA minimum is 4.5:1 | 25 Dec 2026 |
| Setup is safe | Installing, refusing to overwrite, removing and rolling back all kept the user's notes and surveys | 25 Dec 2026 |

**Overall status:** 41 of 58 acceptance checks are verified, 4 are pending, 10 are blocked by missing outside evidence and 3 failed. The failures are kept on record. See the [full checklist](docs/acceptance.md), the [validation record](docs/VALIDATION.md) and the [build checksums](docs/RELEASE.md).

## Architecture

```mermaid
flowchart TB
  A["USGS SR 530 surveys<br/>4 ZIP files"]
  B["fetch.ps1<br/>MD5 check"]
  C{"pilot.py<br/>same units and<br/>height reference?"}
  D["Shared 0.5 m grid<br/>later minus earlier"]
  X["Rejected<br/>2 surveys"]
  E[("GeoTIFF maps<br/>volume_budget.csv<br/>section.csv")]
  F["app.py<br/>build offline page"]
  G["Desktop window<br/>Qt WebEngine"]
  H["Browser file"]
  I[("reviews.sqlite<br/>section notes")]
  J[("areas.sqlite<br/>review areas")]
  A -->|download once| B
  B --> C
  C -->|yes| D
  C -->|no| X
  D -->|published only when complete| E
  E -->|hashes checked on open| F
  F --> G
  F --> H
  G <-->|reviews.py| I
  G <-->|areas.py| J
  classDef blue fill:#1458C8,stroke:#09254A,color:#FFFFFF
  classDef navy fill:#09254A,stroke:#1458C8,color:#FFFFFF
  classDef orange fill:#FF973D,stroke:#BA4800,color:#071A33
  classDef plain fill:#FFFFFF,stroke:#BA4800,color:#09254A,stroke-dasharray:4 3
  class A,B,C,D blue
  class E,I,J navy
  class F,G,H orange
  class X plain
```

Blue is input and processing, navy is saved data, and orange is what you open. Dashed boxes are rejected input.

| Part | File | What it does |
|---|---|---|
| Download | [fetch.ps1](scripts/fetch.ps1) | Gets the survey files and checks them against the USGS catalogue |
| Measurement | [pilot.py](src/pilot.py) | Checks units and height reference, builds one grid, adds up cut and fill |
| Alignment test | [audit.py](src/audit.py) | Recalculates the volumes and tests the rejected correction |
| App | [app.py](src/app.py) | Builds the page and runs the desktop window |
| Notes | [reviews.py](src/reviews.py) | Keeps every note and undo with author and time |
| Areas | [areas.py](src/areas.py) | Checks each outline and keeps every version |
| Interface | [index.html](web/index.html) | Map layers, section, area editor and exports in one offline file |
| Windows app | [Entry.cs](packaging/windows/Entry.cs) | Starts the private Python and handles setup |

**Design choices**

- There is no server. The interface is one self-contained file that opens without a network.
- A run's ID comes from its code and its data, so the same input gives the same ID.
- Areas use their own database, so an older version of the app still opens the notes after a rollback.

The [architecture document](docs/ARCHITECTURE.md) lists every output and its fields.

**Built with** Python 3.11.9, NumPy 1.26.4, Rasterio 1.4.3 with GDAL, PySide6 6.8.3, SQLite, plain HTML, CSS and JavaScript, and a small C# launcher. [Exact versions](requirements.lock)

## Get started

You need Windows x64, Git, PowerShell 7.5 or later, a D: drive and 10 GiB of free space. The scripts only run from the exact folder below. Internet access is needed for setup and download.

```powershell
git clone -c core.autocrlf=false https://github.com/Funkevi/geomeasure.git "D:\Chatgpt projects\TerraMetrics-AI"
Set-Location "D:\Chatgpt projects\TerraMetrics-AI"
. .\scripts\bootstrap.ps1
.\scripts\setup.ps1                                       # private Python, nothing installed system-wide
.\scripts\fetch.ps1 -Audit                                # the four USGS surveys
.\.local\envs\python\python.exe -B src/pilot.py           # compare and save a run
.\.local\envs\python\python.exe -B src/app.py             # open the app
```

| To do this | Run |
|---|---|
| Create a browser file instead | `.\.local\envs\python\python.exe -B src/app.py --web` |
| Recheck every cell | `src/app.py --test`, then `tests/observations.py`, with the same Python |
| Download only the two surveys in use | `.\scripts\fetch.ps1` without `-Audit` |

Setup on a second computer has not been tested yet. The browser file contains the survey elevations, so treat it like survey data. The [user guide](docs/HOW_TO_USE.md) has the full walkthrough.

## Five-minute walkthrough

1. Open **Survey details** and confirm the dates, units and height reference.
2. Switch between **Earlier**, **Later**, **Coverage** and **Change**.
3. Click the map or move the slider to see a cross-section.
4. Choose **Mark area** to outline part of the map and read its own cut and fill. **Review and save** keeps it.
5. Open **Section notes**, add your name and what you see, then choose **Save note**.
6. Choose **Export report**, then **Save CSV**. Files go to the `runtime` folder.

## Project layout

```text
demo/        video and screenshots from runs on three datasets
docs/        guide, architecture, validation, checklist, screenshots
packaging/   Windows launcher and installer source
scripts/     setup and download commands
src/         comparison, alignment test, notes, areas and desktop window
tests/       automated checks
web/         interface shared by the desktop app and browser
```

Folder and program names keep the project's original name, TerraMetrics-AI.

## Limits

- It covers one 256 m square and one pair of dates.
- Water and plants were not removed, and they can look like ground change.
- No independent ground survey was available, so the error in the volumes is unknown.
- It cannot give the size of the 2014 landslide, a stockpile inventory or a certified quantity.

## Troubleshooting

| What you see | What to try |
|---|---|
| Missing survey | Run `fetch.ps1` again, or restore the original ZIP files. See the [data guide](docs/DATA.md). |
| Notes are missing | The desktop app and the browser file keep separate notes. Open the one you used before. |
| A second window closes | Only one desktop window can be open at a time. |

## Documentation

[User guide](docs/HOW_TO_USE.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Checklist](docs/acceptance.md) · [Data guide](docs/DATA.md) · [Model status](docs/MODEL.md) · [Decisions](docs/decisions.md) · [Release notes](docs/RELEASE.md) · [Origins](ORIGIN.md)

## Credits

Elevation surveys: U.S. Geological Survey, [State Route 530](https://doi.org/10.5066/F7T72FPK), [Nauset Light Beach](https://doi.org/10.5066/P9GA5RJD) and [Whiskeytown Lake](https://doi.org/10.5066/P9HEDYNT) data releases. The maps in the screenshots and the demo video are drawn from these surveys by GeoMeasure. USGS has not reviewed or endorsed this app.

No licence has been chosen for the source code yet, so please ask before reusing it. Libraries keep their own licences. See [origins](ORIGIN.md).
