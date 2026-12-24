# GeoMeasure 0.2.1 · local preview

| File in dist/windows | SHA-256 |
|---|---|
| TerraMetricsAI/TerraMetricsAI.exe | 1C3CBBF844E90770C090F5A4AEA342C1863DF028DD9E271B36ADE733458BF746 |
| TerraMetricsAI-Setup-x64.exe | ABD7DE576250840CA794853CFBC764A406BAD4FF2BF08AEF0B525F310356B5D3 |
| GeoMeasure-0.2.1-portable.zip | F3F0584BFCA12725E4B330BFCAF52CF76AC765E795A623882B7D12CF78A5AA6E |

Unsigned local build of 2026-12-25. On this computer setup filled an empty folder, refused an occupied one, and removing the program kept every run, review and setting. Going back to 0.2.0 and forward again worked. tests/lifecycle.py repeats these checks. A clean Windows account, signing and redistribution review are still open.

The build scripts run in the PowerShell included with Windows. The interface keeps its blue, orange and white colours with new roles: blue header, white page, navy side panel and orange actions. An open window now follows a live Windows light or dark change.

Reviewers can mark part of the map, correct its corners and measure it on its own. Every version stays in `runtime/areas.sqlite`, which 0.2.0 ignores.

## Previous release notes

# GeoMeasure 0.2.0 · local Windows preview

Target repository is Funkevi/geomeasure. No remote release has been published. These unsigned files were built and checked locally. The installation is tied to this project's D: path. Keep the catalog and original ZIPs separate from the software.

| Relative to dist/windows | SHA-256 |
|---|---|
| TerraMetricsAI/TerraMetricsAI.exe | 18B114BEF2C88E64A9656AC03812675F16DDD8C80314E9FB9C27408B29814FD4 |
| TerraMetricsAI-Setup-x64.exe | 0D17E21D48F1E2EC18E3EF687061DF19FD959A63F3A89D22AD7F251193007DF9 |
| GeoMeasure-0.2.0-portable.zip | 91D31BAA3CAD8E955F7F344D542F5EEBAD883042ECB51A7F50475562A96F5755 |

The EXE depends on adjacent files. Setup copies the sibling TerraMetricsAI folder, checking hashes before activation. It requires that folder in addition to setup itself. The portable archive contains the folder. All 4,911 ZIP entries matched the manifest or its digest. Installer, installed app and portable directory app each returned 0 in local test mode. No fresh machine test, signing, redistribution approval or clean uninstall proof is claimed.

## Build from a prepared source tree

The bundled Windows .NET Framework x64 C# compiler is required for the launchers. Use an empty output directory and no previous installed folder. Preserve previous outputs separately within this project.

```powershell
. .\scripts\bootstrap.ps1
.\packaging\windows\build.ps1
.\packaging\windows\test.ps1
.\packaging\windows\zip.ps1
.\.local\envs\python\python.exe -B tests/delivery.py
```

The test script installs a copy when none exists. It also writes screenshots and a CSV. New builds may have different hashes. See [the guide](HOW_TO_USE.md) for backup, launch and manual removal instructions. Public distribution requires the outstanding [acceptance checks](acceptance.md) and third-party licensing review.

## Fresh directory replay

The tested ZIP extracted all 4,911 files in a new local directory containing spaces and a Unicode character. The extracted application passed with a system-only PATH. An active desktop lock blocked a simultaneous launch. Setup returned exit 2 when an existing installation was present and preserved its 4,910 files and the original survey run. These checks used the current Windows host. Fresh-host installation, rollback and uninstall are separate outstanding checks.

## Local removal and rollback procedure

Close GeoMeasure. Preserve the entire installed directory by moving it to an unused backup folder under the same D: project. The installer activates only when the installed directory is absent. To return to a previous build, restore its entire directory as installed, then open TerraMetricsAI.exe. Keep data, runs and runtime in the project root. This preserves the survey archives, GeoTIFF and CSV results, theme settings and SQLite review history. The installer performs no system registration and has no automatic uninstaller.

Use tests/lifecycle.py with the existing verified 0.2.0 installation and archived 0.1.1 build to replay the local procedure. Close other instances first. The script keeps the original installation as a same-volume backup, restores it on normal completion or a handled failure, and leaves uniquely named test copies in .local/state. If the test host itself stops mid-run, check the newest lifecycle folder for original-020 and verify the release digest before restoring it.

See the [local Windows runtime inventory](../packaging/windows/THIRD_PARTY.md) for dependency provenance and the outstanding notices review.

The current-host rehearsal confirmed reversible application-only removal, launch of the archived 0.1.1 build, refusal of a damaged package and manifest-verified reinstall of 0.2.0. The original installation was restored. The full review-preservation test is pending replay with a logical SQLite comparison. The original test expected byte-for-byte stability, while a separate test showed the database header changes during a read with no change to records.
