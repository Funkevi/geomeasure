# GeoMeasure 0.2.0 runtime inventory

This inventory describes the tested Windows bundle. A redistribution decision still requires a review of all bundled native components and their notices.

| Bundled component | Version | Where to inspect upstream terms |
|---|---|---|
| CPython embedded x64 | 3.11.9 | `python/LICENSE.txt` |
| PySide6, PySide6 Addons, PySide6 Essentials, Shiboken6 | 6.8.3 | Corresponding directories under `python/packages/*.dist-info`, including wheel metadata and any bundled licenses |
| Rasterio | 1.4.3 | `python/packages/rasterio-1.4.3.dist-info` |
| GDAL | 3.9.3 | Rasterio wheel and native library inventory. Review GDAL, its linked libraries, projection data and notices together. |
| NumPy | 1.26.4 | `python/packages/numpy-1.26.4.dist-info`. Review bundled native libraries as well. |
| Affine, attrs, certifi, click, click-plugins, cligj, pyparsing | See [pinned versions](../../requirements.lock) | Corresponding wheel metadata and license files in their `*.dist-info` directories |

The Qt WebEngine and Chromium binaries ship with the PySide6 runtime. The next redistribution review must identify their exact constituent versions, collect applicable notices, and establish the distribution terms that apply to the selected Qt build. The Windows .NET Framework compiler is used in place, and results depend on the host .NET Framework. No compiler is shipped in the ZIP.

The [survey archive terms](../../docs/DATA.md) are tracked separately. The GeoMeasure package does not bundle the original USGS archives. The installer is an original C# launcher and directory installer. No PyInstaller or Inno Setup runtime is included.

See [project provenance](../../ORIGIN.md) and [release checks](../../docs/RELEASE.md).
