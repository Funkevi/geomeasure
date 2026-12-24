# GeoMeasure acceptance ledger

Revision 3 • initial 0.1.1 checks retained below. The dated 0.2.0 follow-up supersedes earlier results. Paths are relative to the project. Run the [validation sequence](VALIDATION.md) with the prepared embedded Python. Test names below refer to scripts in tests/ unless otherwise specified. Estimated effort excludes waiting for access, surveys, reviewers and release approval.

| ID | Requirement | Command or dependency | Expected | Observed and evidence | Status |
|---|---|---|---|---|---|
| G0 | D: isolation | scripts/doctor.ps1 | Deny external paths without writing | Four denied, root and temp on D:, reports/doctor.txt | verified |
| G0.1 | Headroom | delivery.py | Under 10 GiB | 4.47 GiB, reports/delivery-020.txt | verified |
| G1 / TerraMetrics-01 | Source pairing | scripts/fetch.ps1 -Audit | Original archives match catalog | Four MD5 matches, two compatible, docs/DATA.md | verified |
| G1.1 | Overview XML | Get-FileHash -Algorithm MD5 | Catalog match | Mismatch excluded, data/quarantine | failed |
| G2 / TerraMetrics-01 | Grid and reference | observations.py test_01_reject | Fail closed for missing reference or scale conflict | Rejected Nov 10 and July 1, reports/replay.txt | verified |
| G2.1 | Independent preparation | Stable patch and independent reference inventory | Separate alignment and holdout areas | Unavailable, no adjustment performed | blocked |
| G3 / TerraMetrics-04 | Baseline on real data | observations.py test_06_source | Recompute source window, max difference below 0.00001 m | 262144 cells, max 0.000003815 m, reports/replay.txt | verified |
| G4 / TerraMetrics-03 | Separate scar and pile experiments | Reviewed HDF5 pairs and local pile polygons | Real batch and restart evidence | No authorized local pile labels or inspected multispectral training set, docs/MODEL.md | pending |
| G5 / TerraMetrics-02 | Control disjointness | observations.py test_02_control | Reject repeated IDs | Guard rejected overlap, no field controls fitted | verified |
| G5.1 / TerraMetrics-02 | Calibrated reconstruction | Raw imagery, camera parameters and check targets | Independent reprojection and map errors | No local campaign, docs/MODEL.md | blocked |
| G5.2 / TerraMetrics-04 | Positive and signed quantities | observations.py test_04_totals | Fill minus cut and area mask | 0.25 m² per cell, missing row excluded, reports/replay.txt | verified |
| G5.3 / TerraMetrics-05 | Failure regressions | observations.py | Identical grid zero and reversal invariant | Passed on real grids, reports/replay.txt | verified |
| G5.4 / TerraMetrics-05 | Independent accuracy | Surveyed sections, stable slopes and controls | Error, bias and uncertainty | Unvalidated. No independent observations | blocked |
| G5.5 / TerraMetrics-05 | Water, tilt and large holes | Water and control masks | Measured exclusions and detection limit | Only raster masks and warnings, docs/VALIDATION.md | pending |
| G5.6 / TerraMetrics-05 | Hidden toes, base and mass | Surveyed toe, density and base | Reject unsupported claims | No pile or mass workflow, no values published | blocked |
| G5.7 / TerraMetrics-05 | Near-zero net and differing known datums | Reviewed compatible and incompatible pairs | Preserve gross, reject incompatible | No such approved test pair | blocked |
| G5.8 / TerraMetrics-06 | alignment.json | src/pilot.py | Grid and explicit adjustment state | runs/b418b4fedbd50d12/alignment.json, registration unverified | verified |
| G5.9 / TerraMetrics-06 | coverage.tif and difference.tif | observations.py test_06_source | Independent TIFF read | Both decoded and checked, reports/replay.txt | verified |
| G5.10 / TerraMetrics-06 | volume_budget.csv | observations.py test_export | Desktop CSV matches CLI | Exact text parity, reports/replay.txt | verified |
| G5.11 / TerraMetrics-06 | Cross-section | tests/proof.py | 512 centre coordinates and elevations | 512 centres and 1,536 elevations/differences matched, reports/proof.txt | verified |
| G5.12 / TerraMetrics-06 | checkpoint_residuals.csv | Independent surveyed checkpoints | XYZ residuals | Missing checkpoints, no placeholder | blocked |
| G5.13 / TerraMetrics-06 | uncertainty_breakdown.json | Reviewed residual blocks and boundaries | Stable interval | No independent residuals, interval null | blocked |
| G5.14 / TerraMetrics-06 | toe_revisions.gpkg | Reviewed pile boundaries | Versioned toe geometry | No pile observations | blocked |
| G6 | Local web and desktop | src/app.py --test | Same view and CSV | docs/images/overview.png, reports/windows.txt | verified |
| G6.1 | Review corrections | SQLite, versioned edits and undo | Persist and resolve conflicts | Notes and area outlines keep every version. Undo, stale saves and export passed, area budgets matched GDAL. tests/review.py, tests/area_check.py, tests/matrix.py | verified |
| G6.2 | Desktop theme and layout | packaging/windows/test.ps1 | Light, Dark, preserve section, save setting | Row 210 preserved, desktop writes preference, docs/images/results.png | verified |
| G6.3 | Browser persistence | browser.py | Dark after reload, blocked storage fallback, current System | Four assertions passed, reports/browser.txt | verified |
| G6.4 | Responsive view | src/app.py --test | No horizontal overflow | 360 px and 200% zoom, docs/images/mobile.png and zoom.png | verified |
| G6.5 | Interaction matrix | Manual review | Live OS switch, desktop relaunch, keyboard, AA contrast, high DPI | 0.2.1 passed live system theme, relaunch, keyboard only, contrast in both themes and 125, 150 and 200% scale. tests/matrix.py, tests/scheme_check.py | verified |
| G6.6 | Recovery matrix | Cancellation, missing files, competing instances | Preserve existing run | Crash and retry, locked and read-only storage, second launch, 281 character path and blocked network all kept the saved run. tests/resilience.py, tests/matrix.py | verified |
| G6.7 | Theme during processing | Worker dialog | Switch without data loss | Selector exercised while processing in 0.2.0 | verified |
| G7 | Windows binaries | packaging/windows/test.ps1 | Portable, setup and installed exit 0 | All three passed locally, reports/windows.txt | verified |
| G7.1 | ZIP integrity | delivery.py | File hashes and source parity | 4911 entries, reports/delivery-020.txt | verified |
| G7.2 | Public release | Fresh standard user and license review | Fresh install, rollback and uninstall proof | Unsigned. No separate account, no distribution approval | pending |
| G7.3 | Server | Separate authorization | Keep deployment disabled | No server or cloud launch | out of scope with reason |
| G8 | Operational use | Named reviewer, field tolerances, independent comparison | Signed acceptance | Research only | blocked |

**Planning estimates.** Allow approximately 1–2 engineering days for the remaining UI and Windows smoke matrix with a clean machine, 3–5 days for review persistence and packaging hardening, and 1–2 weeks for an initial registration and uncertainty study after suitable controls arrive. The separate training and stockpile studies have no evidence-based completion date.


## Documentation checks

| ID | Requirement | Test | Expected | Observed | Status |
|---|---|---|---|---|---|
| DOC-1 | Local links and screenshots | tests/proof.py | Targets resolve and no embedded text/EXIF | 47 references including heading anchors, eight PNGs, reports/proof-020.txt | verified |
| DOC-2 | Diagrams | Mermaid rendering | README and architecture diagrams render | All diagrams rendered offline. tests/diagrams.py | verified |
| DOC-3 | Fresh instructions | Clean Windows test | Setup, offline replay and removal | Existing workspace replay only | pending |

## 2026-12-22 · follow-up

| ID | Check | Command | Expected | Observed | Status |
|---|---|---|---|---|---|
| G1.1 | Official catalog recheck | scripts/metadata.ps1 | Published MD5 | Direct retrieval repeated discrepancy. Original and retry held under data/quarantine, see check0.json. Recheck after provider update. | failed |
| G2.1a | Spatially separated trial | src/audit.py | Reduce held discrepancy | 5.2994 → 6.6896 m RMS. Rejected without applying. Retry only with independently reviewed stable patches and a new holdout. | failed |
| G5.4a | Independent arithmetic | src/audit.py | Each total within 0.01 m³ | All four within 0.000101 m³ across 512 source rows. No field reference. reports/registration-abb873dfe8af | verified |
| G5.7a | Near-zero net, real 16 × 16 crop | tests/regression.py | Retain both signs | 20.6041 m³ cut and 20.7073 m³ fill retained, 0.1032 m³ net | verified |
| G5.7b | Held-out separation | tests/review.py and tests/regression.py | Mixed split rejected | 22 fit, 39 withheld, no pilot overlap, original trial rejection reproduced | verified |
| G6.1a | SQLite section reviews | tests/review.py | Stale write refused, recovery intact | 5 invalid edits refused, revision history and backup restoration passed | verified |
| G6.1b | Rendered section reviews | tests/interaction.py --desktop and --browser | Save, reload, undo with reviewer | 14 assertions in each mode passed, reports/interaction--desktop.txt and reports/interaction--browser.txt | verified |
| G6.2a | Colour and selected-row export | tests/palette.py | Label contrast ≥4.5, controls ≥3, profile matches | reports/palette-020.txt, row 210 all 1536 values passed | verified |
| G6.6a | Cancel owned worker | src/app.py --test --cancel | Cancel and restart | Observed owned worker stopped, next launch passed | verified |
| G7.1a | 0.2.0 packages | tests/delivery.py | All entries match | 4911 checked, source parity, three hashes, reports/delivery-020.txt | verified |

## 0.2.0 delivery and recovery follow-up

| ID | Check | Command | Expected | Observed | Status |
|---|---|---|---|---|---|
| G6.5a | Display scale and keyboard | tests/offline.py --desktop with QT_SCALE_FACTOR 1.25 and 1.5 | Keyboard section and focus, notes, export | 15 interactions at each scale passed, reports/offline-1.25.txt and offline-1.5.txt | verified |
| G6.6b | Missing real input | tests/recovery.py | Refuse processing and preserve prior run | December lookup withheld in test only, no worker started and saved manifest matched | verified |
| G6.6c | Offline renderer | tests/offline.py --desktop | No external WebEngine requests | No external scheme observed at either scale, Qt request interceptor active | verified |
| G6.6d | Competing launch | tests/portable.py | Refuse a second session | Desktop lock prevented launch, reports/portable-020.txt | verified |
| G7.1b | Fresh portable extraction | tests/portable.py | Launch with no Python on PATH | Fresh Unicode directory, 4911 entries, system-only PATH, exit 0 | verified |
| G7.2a | Replacement protection | tests/installer_guard.py | Protect existing install and survey | Installer exit 2, 4910 files and survey manifest preserved | verified |
| G7.2b | Fresh Windows environment | Separate qualified machine or account | Offline installation, rollback, uninstall | Existing host and new extraction passed. Separate environment unavailable. | blocked |


| G7.2c | Local removal and rollback | tests/lifecycle.py | Preserve survey, launch old release | Restored 0.1.1 launched with real inputs and saved run was preserved | verified |
| G7.2d | Local damaged package and reinstall | tests/lifecycle.py | Refuse damaged package and install verified payload | Refused checksum failure, confirmed manifest and launched 0.2.0, original restored | verified |
| G7.2e | Review history in full lifecycle | tests/lifecycle.py | Preserve logical schema and rows | 0.2.1 rehearsal kept the review schema and rows through removal, 0.2.0 rollback, damaged package and reinstall | verified |
