# GeoMeasure demo

![Animated preview of GeoMeasure running on three datasets, at double speed](preview.gif)

**[Download the full video](https://github.com/Funkevi/geomeasure/raw/main/demo/geomeasure-demo.mp4)** (mp4, 5:00, 11 MB, no sound) · [Back to the project](../README.md)

## What was run

| Place | Data | Cut | Fill | Net |
|---|---|---:|---:|---:|
| Oso, Washington | USGS aerial surveys, November and December 2014. The app's own site | 39,050 m³ | 17,568 m³ | −21,482 m³ |
| Nauset Light Beach, Massachusetts | USGS drone surveys, 14 and 20 September 2023, around Hurricane Lee | 3,189 m³ | 459 m³ | −2,731 m³ |
| Whiskeytown Lake, California | USGS aerial surveys, December 2018 and June 2019 | 114,529 m³ | 2,340 m³ | −112,189 m³ |

The surveys show visible surfaces, so trees and cars count as ground. At Whiskeytown most of the loss is a stand of trees that was gone by June.

## How it was made

Recorded on 25 December 2026. The app is built for one fixed sample. The other places ran in separate copies with the sample settings changed and the calculations left as they are. Nauset and Whiskeytown also needed a small reader, because their files use a different format.

The windows and clicks are real. The pointer, captions and title cards were added by the recorder, and sped-up waits carry a "Time-lapse" label. There is no sound.

## Screenshots

### Oso, Washington

| | |
|---|---|
| ![GeoMeasure, Oso, Washington: the real files being processed](screenshots/oso-00-run.png) | ![GeoMeasure, Oso, Washington: the change map and volume budget](screenshots/oso-01-overview.png) |
| The real files being processed | The change map and volume budget |
| ![GeoMeasure, Oso, Washington: a slice through the ground at both dates](screenshots/oso-02-section.png) | ![GeoMeasure, Oso, Washington: one part measured on its own](screenshots/oso-03-area.png) |
| A slice through the ground at both dates | One part measured on its own |
| ![GeoMeasure, Oso, Washington: the saved area and its history](screenshots/oso-04-area-saved.png) | ![GeoMeasure, Oso, Washington: the CSV exports](screenshots/oso-05-export.png) |
| The saved area and its history | The CSV exports |
| ![GeoMeasure, Oso, Washington: dark theme](screenshots/oso-06-dark.png) |  |
| Dark theme |  |

Data: U.S. Geological Survey, [State Route 530 data release](https://doi.org/10.5066/F7T72FPK).

### Nauset Light Beach, Massachusetts

| | |
|---|---|
| ![GeoMeasure, Nauset Light Beach, Massachusetts: the real files being processed](screenshots/nauset-00-run.png) | ![GeoMeasure, Nauset Light Beach, Massachusetts: the change map and volume budget](screenshots/nauset-01-overview.png) |
| The real files being processed | The change map and volume budget |
| ![GeoMeasure, Nauset Light Beach, Massachusetts: a slice through the ground at both dates](screenshots/nauset-02-section.png) | ![GeoMeasure, Nauset Light Beach, Massachusetts: only the beach, without cars, trees and the car park](screenshots/nauset-03-beach.png) |
| A slice through the ground at both dates | Only the beach, without cars, trees and the car park |
| ![GeoMeasure, Nauset Light Beach, Massachusetts: the height reference and sources](screenshots/nauset-04-details.png) |  |
| The height reference and sources |  |

Data: U.S. Geological Survey, [Nauset Light Beach data release](https://doi.org/10.5066/P9GA5RJD).

### Whiskeytown Lake, California

| | |
|---|---|
| ![GeoMeasure, Whiskeytown Lake, California: the real files being processed](screenshots/whiskeytown-00-run.png) | ![GeoMeasure, Whiskeytown Lake, California: the change map and volume budget](screenshots/whiskeytown-01-overview.png) |
| The real files being processed | The change map and volume budget |
| ![GeoMeasure, Whiskeytown Lake, California: a slice through the ground at both dates](screenshots/whiskeytown-02-section.png) | ![GeoMeasure, Whiskeytown Lake, California: where data exists](screenshots/whiskeytown-03-coverage.png) |
| A slice through the ground at both dates | Where data exists |
| ![GeoMeasure, Whiskeytown Lake, California: a note explaining the change](screenshots/whiskeytown-04-note.png) |  |
| A note explaining the change |  |

Data: U.S. Geological Survey, [Whiskeytown Lake data release](https://doi.org/10.5066/P9HEDYNT).
