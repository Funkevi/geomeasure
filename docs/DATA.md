# Oso observation card

[USGS SR 530 release](https://doi.org/10.5066/F7T72FPK) • [ScienceBase catalog](https://www.sciencebase.gov/catalog/item/5702a5a3e4b0328dcb817435). The November and December files are USGS structure-from-motion visible surfaces. Day precision, no inferred UTC acquisition hour. The images in this guide show our own map rendering of the public USGS measurements. The per-survey metadata and USGS attribution travel with the data. Check the provider distribution and liability statements before reuse. No restricted labels, photos or external basemap are bundled.

| Archive | Bytes | Published MD5 | Decision |
|---|---:|---|---|
| sr530_2014_11_01.zip | 23,796,625 | 18583d2f9cc51738c18cd9b5cabfcc25 | Earlier grid |
| sr530_2014_12_01.zip | 172,764,435 | 3f5c369008abaf9d259f0e0df450663f | Later grid |
| sr530_2014_07_01.zip | 111,653,293 | 982cdf911efd02ef16670db63118651b | Rejected scale |
| sr530_2014_11_10.zip | 69,467,264 | 2d9ae1663bb2ac1cffba20c81544e23d | Missing vertical datum |

All four archive hashes matched. The separately downloaded overview XML differed from the catalog MD5. Exclude it from the calculation. Both selected archives explicitly document metres above NAVD88 (GEOID12A). The July metadata says metres but median elevations near 291 versus 89 are suspect. A 20 m median discrepancy guard triggers manual review for this Oso sample. It is a screening rule, not a validated tolerance. No conversion was assumed.

Reproducible extent in NAD83 / UTM zone 10N is [585528, 5348051, 585784, 5348307] metres. Row 0 is north. Pixel centres are offset by half a cell. Smaller footprints, water exclusion and stable-ground registration would change the answer. Missing pixels have sentinel −32767 on disk. Coverage uses 1 for common support, 0 for excluded, 255 reserved. All inputs belong to a single exploratory site. No holdout or human labels exist.

