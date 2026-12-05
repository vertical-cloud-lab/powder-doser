# El Kassem's 10-powder auger-dosing data, re-read against our battery

These are the numbers behind El Kassem, Heider, Brinz, Markert, *J. Drug Deliv. Sci. Technol.* 60 (2020) 101950
(paywalled). They are transcribed from the first author's open-access dissertation, which reports the same study
in full:

> B. El Kassem, *Machine design for auger dosing of powders by utilizing DEM simulations and
> multivariate-regression-based experimental analysis*, Dissertation, RWTH Aachen University (2021),
> [doi:10.18154/RWTH-2021-02069](https://doi.org/10.18154/RWTH-2021-02069),
> [record 814145](https://publications.rwth-aachen.de/record/814145).

The dissertation is "All rights reserved". Only its published numbers are copied here, with this citation. The
PDF and its text are not committed. What the comparison means is in [`../RELEVANCE.md`](../RELEVANCE.md#what-the-dissertations-data-say-about-our-doser).

| File | What |
|---|---|
| [`extract_tables.py`](extract_tables.py) | Parses `pdftotext -layout` output of the dissertation into the two CSVs. It fixes two powder-name typos in the source and one table row that wraps over three lines |
| [`runs.csv`](runs.csv) | 72 dosing runs (Tables 3.1 to 3.3). Columns: auger (A, B, C), its fill volume per revolution and geometry, speed (400, 600, 800 rpm), powder, feed rate (mg/s), its RSD, the share of the fill dosed, and dosing time |
| [`powders.csv`](powders.csv) | 10 powders (Tables 2.2 and 2.3). Columns: d10, d50, d90, span, shape, bulk, tapped and true density, porosity, compressibility, permeability, moisture, Carr index and angle of repose |
| [`analyze.py`](analyze.py) | Computes fill fraction (mass per revolution ÷ bulk density × swept volume), the speed exponent (mg/s ∝ rpm^a), Spearman correlations and leave-one-powder-out fits. Writes [`result.json`](result.json) and [`tables.md`](tables.md) |
| [`figure.py`](figure.py) | [`elkassem_vs_battery.png`](elkassem_vs_battery.png): El Kassem's auger C against Sam's battery at 45° and 30 rpm (handbook angle of repose and bulk density from `../../runs/heldout-powders/data/`) |

```bash
# the PDF comes from the RWTH record above (about 9.7 MB); keep it out of the repo
pdftotext -layout /tmp/814145.pdf /tmp/diss.txt
python extract_tables.py /tmp/diss.txt && python analyze.py && python figure.py
```
