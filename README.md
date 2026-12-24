# GeoMeasure

Compare two surveys near Oso, Washington to see where the visible surface rose or fell, how much material the change represents, and where the observations need review.

![GeoMeasure showing the Oso elevation difference and a linked cross-section](docs/images/overview.png)

**Windows x64 research preview · 0.2.1**  [Illustrated guide](docs/HOW_TO_USE.md) · [Validation](docs/VALIDATION.md) · [Local release notes](docs/RELEASE.md)

## Five-minute walkthrough

For example, check whether the surface rose near the channel between November and December. The displayed budget covers the whole sample square, even when you move the profile. [Read the result](#what-the-numbers-mean) or [troubleshoot a problem](#troubleshooting).

There is no public download. This repository holds the source code and documentation. The app packages and source data are not included. In PowerShell, from the prepared project folder, run `./installed/TerraMetricsAI.exe`. The local installer needs the adjacent application folder. The portable ZIP contains that folder and still requires the original survey ZIPs.

1. From the prepared project, open `installed\TerraMetricsAI.exe`. For the portable edition, open `dist\windows\TerraMetricsAI\TerraMetricsAI.exe`. The Windows filenames retain the internal TerraMetricsAI identifier.
2. Choose **Survey details**. Verify November 1 → December 1, 2014, metres and NAVD88. These are two post-event visible surfaces from the [USGS SR 530 release](https://doi.org/10.5066/F7T72FPK).
3. Switch between **Earlier**, **Later**, **Coverage** and **Change**. Click the map or move the section slider. Orange shows lower elevations and blue shows higher elevations.
4. Select **Section notes**, enter a reviewer and an observation, then choose **Save note**. Reopen to check the history. **Undo last** records a reversal. Notes never change the calculation.
5. Choose **Mark area** to outline part of the map and see its own cut, fill and net. **Review and save** keeps every version. The full result stays the same.
6. Choose **Export report** → **Save CSV**. The desktop saves a copy under `runtime`. Choose **Save section** for the selected row. Use **Theme** to choose Light, Dark or System.

![GeoMeasure in Dark mode with a selected east–west section](docs/images/results.png)

## What the numbers mean

Across a 256 m square, raw cut was 39,049.94 m³ and fill was 17,567.59 m³. The net was **−21,482.35 m³**. Every cell had raster coverage. Water, vegetation and survey registration remain unchecked. This result cannot establish the original slide volume, a stockpile inventory or a certified earthwork quantity.

## Troubleshooting

| Symptom | What to do |
|---|---|
| Missing survey | Restore the original two ZIPs and catalog using the [data guide](docs/DATA.md). |
| Old notes absent | Reopen the same browser file or desktop edition. They have separate local stores. |
| Cannot undo | Enter a reviewer name again after reopening. The last saved note must still be active. |
| A second launch closes | Finish the active desktop session before opening another. |
| Volume looks unexpected | Check date order, the section and water coverage. A trial alignment increased discrepancies and was rejected. |

## Reproduce from source

Use Windows x64 and PowerShell 7.5 or later. The pilot requires the exact folder below. Allow 10 GiB for setup and packaging. The first two acquisition steps require network access to Python.org, PyPI and USGS. Use setup only in a fresh project without a local runtime. No global package install is needed.

```powershell
Set-Location -LiteralPath 'D:\Chatgpt projects\TerraMetrics-AI'
. .\scripts\bootstrap.ps1
.\scripts\setup.ps1
.\scripts\fetch.ps1 -Audit
.\scripts\doctor.ps1
.\.local\envs\python\python.exe -B src/pilot.py
.\.local\envs\python\python.exe -B src/app.py --web
.\.local\envs\python\python.exe -B src/app.py
```

The CLI prints the summary. The web command prints the location of a self-contained HTML file. Opening it needs no server. Use a D:-scoped browser profile and downloads folder. The final command launches the desktop. Without `-Audit`, fetch only obtains the working pair. The observation tests also require the two rejected surveys and a desktop CSV export. See [validation](docs/VALIDATION.md) for tests and [release notes](docs/RELEASE.md) for builds.

## How it works

```mermaid
flowchart LR
  A[USGS ZIP files] --> B[Check metadata and grid]
  B --> C[Compare valid elevations]
  C --> D[GeoTIFF and CSV]
  D --> E[GeoMeasure web view]
  E --> F[Windows desktop]
```

The application uses a deterministic CPU calculation. There are no pretrained weights, model downloads, training jobs or hosted APIs. Keep generated HTML files private because they contain elevations. No cloud deployment is included.

[Architecture](docs/ARCHITECTURE.md) · [Data and terms](docs/DATA.md) · [Model status](docs/MODEL.md) · [Provenance and licensing](ORIGIN.md) · [Acceptance ledger](docs/acceptance.md)

