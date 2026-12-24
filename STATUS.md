# GeoMeasure 0.2.1 · 2026-12-25

Built, installed and checked on this computer. See [release notes](docs/RELEASE.md) and the [checklist](docs/acceptance.md). Open work needs a clean Windows account or outside data, as listed there.

## Earlier status

# GeoMeasure · 0.1.1 local research pilot

Revision 3 SHA-256 0E7B7D37B2697DAFBF0ABC2CCA1A16C082BF9329C47E177B8C5F3B7B6AEC2882. Working folder `D:\Chatgpt projects\TerraMetrics-AI`. Intended repository Funkevi/geomeasure. No push, public release or deployment.

Resume check found the earlier Windows job completed and no active build. The final application, installed copy and sources matched. The three release hashes and 4,909 ZIP entries passed. The project occupied 3.58 GiB of the 10 GiB allocation, with about 58.9 GiB free on D: at resume. The last demonstrated scientific milestone is **G3 raw comparison**. Independent G2/G5 validation, full G6 review, G7 release qualification and G8 approval are open. See [ledger and estimates](docs/acceptance.md).

## Run now

```powershell
Set-Location -LiteralPath 'D:\Chatgpt projects\TerraMetrics-AI'
. .\scripts\bootstrap.ps1
.\.local\envs\python\python.exe -B tests/observations.py
.\installed\TerraMetricsAI.exe
```

Expect five passing checks and the GeoMeasure Oso viewer. The [guide](docs/HOW_TO_USE.md) covers review and export. The saved browser document is `runtime/b418b4fedbd50d12-63b0749a91.html`. No server runs. Survey output is under `runs/b418b4fedbd50d12`. Raw cut 39,049.94 m³, fill 17,567.59 m³, net −21,482.35 m³ across 65,536 m². This is visible-surface change only.

## Work record and next checks

- Ran doctor, acquisition, pilot, UI, Windows build/test, packaging, observation replay, browser checks and archive verification. The source bootstrap and fetch recipe were tightened after the first installation. Local archive replay passed. The revised fresh download sequence has not been run on a clean machine.
- Initial network lookup failed. Authorized retrieval subsequently worked. Overview checksum conflict, July scale discrepancy and November 10 absent datum remain exclusions. The July trial is quarantined under reports/rejected. Do not publish it.
- A previous Qt teardown crash was corrected. The graphics driver warned during software rendering. Offscreen UI checks then passed. Test logs remain local in reports. Prior installation backup remains under .local/state/preview-010.
- Next executable check is `.\.local\envs\python\python.exe -B tests/delivery.py`. Next qualification steps are a clean offline Windows replay and the review workflow. Allow 1–2 days for desktop checks and 3–5 days for review persistence and packaging work. Registration work needs independently identified stable ground and checkpoints. No valid field completion date is known.
- The pilot uses embedded Python and a project-specific directory installer. Full GIS editing, Potree, ML, stockpile, API and optional server components are absent. [Validation](docs/VALIDATION.md) distinguishes numerical agreement from field error.

## 2026-12-22 18:11 local · resumed audit

The previous tool session ended after the direct USGS retry. No active download, Python or build process remained. No exception log establishes why the session ended. D: had 60,005,711,872 bytes free and available RAM was 4,352,794,624 bytes. Master hash unchanged. Direct retry and original XML SHA-256 both equal 889CF0C64E88E24EF28B991080EA01B7D6BFAD6E8D89C63929F018B32971E012. Catalog revision 2020-08-28 lists MD5 a5ba3053485afdd3a6d50c50a8049803 while both 10,746-byte files give 030e1e50ad6d9c4fda46f537697deb98. Files held under data/quarantine. No conclusion about cause. Retry scripts/metadata.ps1 on provider revision or verified alternate delivery. No contact or upload.

### 2026-12-22 · registration trial complete

Run .\.local\envs\python\python.exe -B src/audit.py after bootstrap. Evidence reports/registration-abb873dfe8af. Direct row integration of original inputs reproduces all four totals within 0.000101 m³. Fit on 22 texture-selected patches outside the measurement crop. Elevation RMS discrepancy across 39 held-out patches rose from 5.2994 m to 6.6896 m. Reject the trial shift. No stable-ground evidence, independently surveyed sections or field accuracy estimate. Original run unchanged. Next step is to exercise section reviews and outputs on this run.

## 2026-12-23 04:45 local · 0.2.0 checkpoint

At resume D: had 50,887,090,176 bytes free. Verified no active build, download or desktop worker. The earlier 0.2.0 build and extraction completed. The last verified Windows artifact is dist/windows/GeoMeasure-0.2.0-portable.zip. All 4,911 ZIP entries matched. The extracted executable replayed the real inputs from a fresh Unicode path with a system-only PATH. A second launch was refused while the desktop lock was held.

This increment added and ran tests/recovery.py, tests/offline.py and tests/installer_guard.py. Missing December input stopped before worker creation and preserved the saved manifest. The real desktop viewer passed 15 interactions plus the no-network assertion at both 125% and 150%. The network check denied external schemes at WebEngine level. Setup rejected replacement of the existing installation. See reports/recovery-020.txt, offline-1.25.txt, offline-1.5.txt and installer-guard.txt. A premature map load check and a scaling-dependent focus assertion were corrected in the test harness. No executable source changes were needed.

Run tests/proof.py from the project-local Python to replay the guide and screenshot checks. For repeatable desktop qualification run tests/offline.py --desktop with QT_SCALE_FACTOR set to 1.25 or 1.5. The registration trial remains rejected. Retry only with surveyed stable-ground controls and separate checkpoints spanning the same dates, datum and footprint. A separate standard-user Windows machine or account with confirmed D:-only storage is needed for fresh-host install, rollback and uninstall qualification. This session exercised an empty extraction directory on the existing host. A source and binary redistribution review is also outstanding. See docs/acceptance.md for feature gaps.
Guide replay passed 47 local references including heading anchors and eight screenshot metadata checks. The link test now checks in-page anchors. The real section still matched all 1,536 saved raster values.

## 2026-12-23 18:08 local · lifecycle and source handoff

Local application-only removal preserved the saved run. The archived 0.1.1 application ran against the real Oso pair. The 0.2.0 installer rejected a deliberately truncated copy, then installed the verified payload. All manifest files matched and the reinstalled application launched. The original 0.2.0 installation was restored and its executable digest matched. The final lifecycle assertion expected SQLite database bytes to remain unchanged. A separate check on a copy demonstrated that the review read updates SQLite metadata while retaining identical logical schema and rows. The test now checks logical preservation. The complete lifecycle sequence with that revised assertion has not yet been replayed. The current run and quarantined XML also reverified. See reports/lifecycle-020.txt and reports/lifecycle-preservation.txt.

GitHub returned 404 for Funkevi/geomeasure through the connected Funkevi account. The local CLI has no active login under the project process environment. No public or private upload was made. The existing release gates require separate Windows qualification and review of bundled notices.
