# Data

| File | Rows | Unit | Built by |
|---|---|---|---|
| `emission_factors.csv` | 29 materials | kg CO2e per kg (cradle-to-gate, primary/virgin material) | `scripts/build_factors.py` |
| `transport_factors.csv` | 6 freight modes | kg CO2e per tonne·km | `scripts/build_factors.py` |
| `energy_factors.csv` | UK grid electricity | kg CO2e per kWh (annual average, generation) | `scripts/build_factors.py` |
| `products/*.json` | 3 example products | n/a | written by hand for the course (illustrative, not real BoMs) |
| `products/broken/*.json` | 6 invalid recipes | n/a | deliberately broken, for lesson 6 |

## Source and licence

UK Government **GHG Conversion Factors for Company Reporting 2025** (DESNZ), flat-file version:
<https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2025>

Contains public sector information licensed under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Mapping and caveats

The DESNZ dataset is built for company carbon reporting, not product LCA, so some course names are **proxies**:

- `steel` = "Metal: steel cans"; `aluminium` = "Metal: aluminium cans and foil (excl. forming)"
- `textiles` = "Clothing" (a whole-garment average, much higher than raw fibre)
- `electronics_it` = "Electrical items - IT" (per kg of finished device)
- `rubber_tyres` = "Tyres"; `mixed_metals` = construction "Metals"
- Original values are per **tonne**; the build script divides by 1000 to get per kg.
- Transport: `truck` = all HGVs, average laden; ships = average size class; air = with radiative forcing (RF).

The `source_name` column records the exact DESNZ row for every value. These numbers are fine for learning and rough screening, **not** for published LCA studies.

## Rebuild

```bash
pip install openpyxl
python scripts/build_factors.py
```
