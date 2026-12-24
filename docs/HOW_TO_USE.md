# GeoMeasure · How to use the Oso pilot

**Question**   Where did the photographed surface rise or fall between November 1 and December 1, 2014? Both dates follow the slide. This is a review of elevation change, not an estimate of the original landslide volume.

![GeoMeasure showing the USGS difference map, section and raw volume budget in Light mode](images/overview.png)

**1 · Open the local pilot.** Use Windows x64 with the project at `D:\Chatgpt projects\TerraMetrics-AI`. Keep the project folder, data and runtime together. Use a writable D: drive with space for the application, working copies and backups. No GPU, internet service or model is required to review local files.

- **Installed** — Open `installed\TerraMetricsAI.exe`. The executable keeps its internal name.
- **Installer** — The unsigned `dist\windows\TerraMetricsAI-Setup-x64.exe` needs its adjacent `TerraMetricsAI` directory. It stages a new copy, checks file hashes, then moves it into `installed`. It refuses to replace an existing installation. No shortcuts or registry entries are created. Observe Windows security prompts.
- **Portable** — The unpacked application is `dist\windows\TerraMetricsAI\TerraMetricsAI.exe`. The portable ZIP contains this entire application directory. Extract only inside this project, to a fresh directory. Both versions still require the local survey files and catalog. This preview does not include unrestricted file import or a new-project wizard.
- **Web** — Open the generated HTML in `runtime` with a browser whose profile and download directory are on D:. The single file is self-contained. It contains derived elevations. Keep it private when working with sensitive surveys. No web server runs.

**2 · Check the source before processing.** [USGS Oso survey files](https://www.sciencebase.gov/catalog/item/5702a5a3e4b0328dcb817435) include multiple dates. The working pair is fixed. Place the unmodified ZIPs for 2014-11-01 (23,796,625 bytes) and 2014-12-01 (172,764,435 bytes) under `data/raw` alongside the ScienceBase `item.json` catalog. Each ZIP must include its exact provider TIFF and XML sidecars. See [checksums, terms and rejected surveys](DATA.md). No arbitrary rasters are supported.

Launch starts a local check. **Cancel** stops the current worker. The last published run stays in place. Reopen to recompute unfinished work or reuse an intact completed run. There is no mid-raster checkpoint. **Survey details** shows dates and units. The vertical reference is NAVD88 (GEOID12A). Both heights are in metres. Press Escape to dismiss a dialog.

![GeoMeasure Survey details showing the two dates and vertical reference](images/input.png)

**3 · Compare the two surfaces.** Select **Earlier** and **Later**. North is up. Each side of the map spans 256 m. Choose **Coverage** to see usable cells. A dark gap means no common observation. A valid pixel can still contain water or vegetation. Click a row in the map or focus the section slider and press the arrow keys. The dashed horizontal guide follows the selected row. The section runs west to east, with earlier elevation dashed and later elevation solid.

![Earlier elevation layer with the selected east–west profile](images/analysis.png)

**4 · Read the change.** Return to **Change**. Orange indicates a lower surface and blue a higher one. Colour saturates at ±2 m for legibility. The calculation retains full values. The **Theme** menu offers **Light**, **Dark** and **System**. Desktop settings live in `runtime/theme.txt`. Browser preferences use local storage when available. Changing the theme leaves the cell values and section selection intact.

![GeoMeasure Dark mode with the same raw result and a moved section](images/results.png)

The two positive quantities are cut (39,049.94 m³) and fill (17,567.59 m³). Fill minus cut gives **−21,482.35 m³** net. Their sum gives **56,617.53 m³** gross. Common coverage is 65,536 m² with 0 m² missing in this window. No independent uncertainty interval is available. Do not use these numbers to approve earthworks, establish mass or certify a stockpile.

**5 · Keep a section note.** Choose **Section notes**. Confirm the row, enter **Reviewer** and **Observation**, then select **Save note**. The newest revisions appear first. The desktop stores notes in `runtime/reviews.sqlite`. Browser notes depend on local storage and Web Locks. They stay in the same browser profile and may be specific to the file. If storage is unavailable, copy your note before closing. These stores are separate. Reviewers are self-identified.

To reverse the latest save, open **Section notes**, enter the reviewer again and choose **Undo last**. An undo is recorded alongside the earlier note. A stale save requires you to read the latest history before retrying. Neither action changes the measured raster.

![Section notes showing reviewer and observation fields](images/notes.png)

**6 · Measure part of the map.** Choose **Mark area** under the map. Drag a corner, or choose one and click its new place. With the keyboard, Tab to a corner and press the arrow keys to move it 0.5 m, or hold Shift for 5 m. **Add corner** splits the side after the chosen corner. The area, cut, fill and net update as you move.

![GeoMeasure with a marked area on the change map and its own cut, fill and net](images/area.png)

Choose **Review and save**, enter a reviewer and a reason, then select **Save area**. An outline that crosses itself cannot be saved. To correct it later choose **Edit area** and save again. **Area history** lists every version. **Undo last** goes back one version and records the reversal. If another window saved first, your outline stays open so you can read the history and save again.

The outline is a reviewer's choice, not a surveyed boundary. The full budget, survey files and saved run stay the same. A cell counts when its centre is inside. The desktop stores areas in `runtime/areas.sqlite` and the browser keeps its own copy.

**7 · Save and reopen.** Choose **Export report** then **Save CSV**. Desktop copies use unique `runtime/volume-*.csv` names. The browser uses its configured download destination. The original run retains the GeoTIFFs, budget, provenance, checksums and a fixed row 256 CSV. Moving the viewer slider does not change that saved section. Reopen the EXE or saved HTML to review the same observations. Choose **Save section** to save the selected row as a separate CSV. Desktop section exports use `runtime/section-*.csv`. With a saved area, **Save area file** writes `runtime/area-*.csv` with the budget, reviewer, reason and outline in EPSG:26910.

![Export report dialog with the net change, valid area and CSV control](images/export.png)

## Maintenance

- For a missing or incompatible survey, restore the original provider ZIP and catalog. Never relabel a datum. Use [validation commands](VALIDATION.md) for details.
- If memory runs low, close other workloads and retry this fixed crop. If writing fails, check permissions, disk space and links in the project. There is no alternate drive.
- Offline use requires previously acquired inputs. A missing model does not block this calculation. For a blank renderer use the saved HTML or CLI and retain the error.
- Back up data, runs, runtime and the installed folder in a separate verified D: project subfolder. Close the app before updating. Preserve the prior installation under a different project-local folder before rerunning setup. To restore, put the saved application folder back as `installed` and verify hashes. To uninstall, remove only that application copy after closing it. No automatic uninstaller is included. Recovery and uninstall on a clean account remain untested.
