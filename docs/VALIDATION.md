# GeoMeasure validation · 0.2.0

**Run b418b4fedbd50d12** uses one exploratory Oso footprint, two selected acquisitions and two excluded candidates. There is no field reference, training split or sealed test set. See [data card](DATA.md) and [model status](MODEL.md).

Windows 10.0.26300 x64, PowerShell 7.7.0, 16.89 GB physical memory, Intel family 6 model 154 CPU. Intel Iris Xe driver 31.0.101.4502. Python 3.11.9, GDAL 3.9.3, Rasterio 1.4.3, NumPy 1.26.4 and Qt for Python 6.8.3. CPU only. Recheck measured 4,800,103,558 project bytes including an earlier installation backup.

## Reproduce

From the prepared [project](../README.md) with the four verified originals, run in order. The UI test uses offscreen Qt, saves actual screenshots, writes a new CSV and restores the starting theme. Close other GeoMeasure sessions first.

```powershell
. .\scripts\bootstrap.ps1
.\scripts\fetch.ps1 -Audit
.\.local\envs\python\python.exe -B src/pilot.py
$env:QT_QPA_PLATFORM='offscreen'
.\.local\envs\python\python.exe -B src/app.py --test
.\.local\envs\python\python.exe -B tests/observations.py
.\.local\envs\python\python.exe -B tests/browser.py
.\.local\envs\python\python.exe -B tests/delivery.py
```

Delivery checks require built packages and the installed edition. The browser test renders a fresh view of the versioned run. The tested local UI used software rendering. Restricted Qt launch initially failed. An earlier shutdown crash was resolved by disposing of the page before the profile. Subsequent app and installer test exits were zero. Graphics context warnings persisted in offscreen mode.

## Results

| Measurement | Observed |
|---|---:|
| Cells with complete support | 262,144 / 262,144 |
| Cell area | 0.25 m² |
| Valid / excluded area | 65,536 / 0 m² |
| Cut / fill | 39,049.94 / 17,567.59 m³ |
| Net / gross | −21,482.35 / 56,617.53 m³ |
| Maximum absolute difference from source recomputation | 0.000003815 m |
| Independent field error and 95% interval | Unavailable |

Five observation tests passed in 12.827 s on replay. Tests rejected missing references and the July scale discrepancy, exercised disjoint control IDs, reversed survey order, checked identical-input zero, withheld a row, and matched the saved CSV. A second reader decoded deflated TIFF strips with the standard library. It verified projected coordinates, dimensions and support, then compared every difference against original November pixels and December four-pixel means. This verifies numerical processing only. The same observations cannot independently establish accuracy.

Four browser assertions passed for Dark selection, reload, blocked storage and current System preference. Desktop tests rendered [360 px](images/mobile.png) and [200% zoom](images/zoom.png), kept row 210 through a theme change and exercised the CSV control. Automatic operating-system theme transitions, physical keyboard navigation, visual accessibility audit and fresh-account installation are pending.

No stable-ground patches were independently identified. Water, vegetation, optical artefacts and tilt can dominate the raw budget. Do not report a detection threshold, base sensitivity, resurvey yield or sign-off until the corresponding evidence exists.

The additional command `.\.local\envs\python\python.exe -B tests/proof.py` verified the 512 section coordinates, 1,536 values against the three rasters, both source SHA-256 values, the documented MD5 values, local document links and PNG text/EXIF exclusions. The two executable signatures returned NotSigned.

## 2026-12-22 · 0.2.0 follow-up

Run from the prepared root after bootstrap, one command at a time.

```powershell
.\.local\envs\python\python.exe -B src/audit.py
.\.local\envs\python\python.exe -B tests/regression.py
.\.local\envs\python\python.exe -B tests/review.py
.\.local\envs\python\python.exe -B tests/interaction.py --desktop
.\.local\envs\python\python.exe -B tests/interaction.py --browser
.\.local\envs\python\python.exe -B tests/palette.py
.\.local\envs\python\python.exe -B tests/proof.py
```

### Registration decision

[Registration experiment](../src/audit.py) used a 768 m square. It excluded the central measurement window and a surrounding buffer from fitting and assessment. Candidate 16 m squares required valid observations on both dates and a first-date median slope of at least 0.04 with 95th percentile no higher than 0.65. Those rules identify terrain texture, not stable controls. Alternating easting bands separated training and held-out candidates.

A 25-position search over ±2 pixels on each axis fit 22 patches. The best fit landed on both search limits at column +2 and row −2, subtracting 3.876 m. On 39 separate patches the root mean square elevation discrepancy **increased from 5.2994 m to 6.6896 m**. The residual plane had gradients of approximately −1.02 and −2.53 m/km along easting and northing. These observations do not establish systematic tilt. The trial was rejected and no correction was applied. Replaying the experiment and independently checking the saved patch table reproduced the rejection. Do not retune on this holdout.

A separate double-precision row integration started from the two original archives, recomputed 512 transverse rows and matched all four raw volumes within 0.000101 m³. The calculation shares the original source observations. [USGS field research](https://pubs.usgs.gov/sir/2017/5055/sir20175055.pdf#page=68) includes streamgage profiles. No independently surveyed, date-matched sections covering this exact square were established. Field uncertainty remains unknown.

A regression crop was selected after examining the result for low net-to-gross ratio. Rows 80–95 and columns 96–111 had cut 20.6041 m³, fill 20.7073 m³, net 0.1032 m³ and gross 41.3114 m³. This is an arithmetic edge case, not a validation holdout. Empty support was rejected.

### Review areas

tests/area_check.py compared the page's area measurement with GDAL's polygon mask on the saved difference raster. Of 408 outlines, 135 were valid. The 33 without a cell centred exactly on an edge matched GDAL in cell count, cut and fill. The others differed only by such edge cells. An outline around the full window equalled the saved budget. The page and the database gave the same verdict on all 408. The same test covers saving, reopening, a stale save, repeated undo, 14 refused edits and the exported file, and confirms that the saved run is unchanged. These outlines are test shapes, not observed features.

### Interaction and accessibility

The offscreen desktop and browser modes each passed 14 checks using a real row observation in isolated stores. The right arrow moved the selection from row 210 to 211. Escape dismissed the dialog. History survived reload, an anonymous undo was refused and an identified reversal preserved both revisions. Notes in the browser and SQLite remain separate. Stale-write rejection, five invalid edits, a backup integrity check and restoration were tested directly against the SQLite store. Cancellation stopped the owned calculation. A fresh launch then succeeded. The processing test switched the theme and restored it. All 1,536 exported numeric values for row 210 matched the rasters within 0.000001 m.

Calculated contrast ratios for primary button labels were 6.44:1 in Light and 9.64:1 in Dark. Warning text was 6.16:1 and 7.38:1. Focus on panels was 5.23:1 and 6.57:1. Header focus was 8.09:1. The lowest checked control edge ratio was 3.25:1. These are targeted colour checks, not a full accessibility certification.

The missing-input check redirected only the December lookup. The production archive and survey manifest stayed in place. The app refused to start a worker. At 125% and 150% scaling, the rendered view passed the review and export sequence including keyboard focus. A deny-by-default WebEngine request interceptor observed no external schemes. This is a viewer-level check. Operating-system networking was outside the measurement.
