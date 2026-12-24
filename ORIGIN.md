# GeoMeasure provenance

The GeoMeasure pilot uses original project-specific Python, HTML, JavaScript, C# and PowerShell. No external project, template, model or pretrained checkpoint was imported. The stable internal product and binary identifier is TerraMetricsAI.

[USGS State Route 530 data release](https://doi.org/10.5066/F7T72FPK) provides the visible surfaces. See [survey metadata and exclusions](docs/DATA.md). The [validation record](docs/VALIDATION.md) documents the fixed grid comparison. Signed differencing and summation implement the project specification. No uncertainty model was fitted. All screenshots show local renderings of these public observations.

## Runtime provenance and licensing

The embedded [CPython 3.11.9 Windows distribution](https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip) uses the Python Software Foundation license. The executable signature was checked at setup. Binary dependencies were obtained from PyPI. [Pinned versions](requirements.lock) match the pilot runtime. The Windows system .NET Framework compiler was used in place. No compiler or third-party project source was copied into the application.

- PySide6, Essentials, Addons and Shiboken6 6.8.3 include LGPL/GPL licensing options. Review Qt WebEngine and Chromium third-party notices and applicable source and relinking obligations before any distribution.
- Rasterio 1.4.3 and its packaged GDAL 3.9.3 components, NumPy 1.26.4 and bundled native dependencies retain their upstream terms. Rasterio, NumPy, affine, click, click-plugins and cligj use BSD-family terms. attrs and pyparsing use MIT terms. certifi uses MPL 2.0. Inspect the included distribution metadata for full terms.
- No original-code license was supplied. No license is granted here. The unsigned build is for local review only. A complete redistribution and security review is outstanding.
