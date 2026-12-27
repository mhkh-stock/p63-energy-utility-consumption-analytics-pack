# P63 Documentation (SAMPLE)

NoorGrid Facilities is fictional; all data is synthetic SAMPLE data
(seed 63) and tariffs are SAMPLE rates. Total 2025 utility cost
PKR 200,095,368 on 4,116,027 kWh (34.70% peak), gas 115,171 m3 and
water 45,308 m3 across 10 sites and 26 meters. Savings opportunity
PKR 4,043,875/year under the assumptions in `docs/method.md`.

## Pipeline

`python src/run_all.py` runs, in order: `generate_data` (raw CSVs with
planted defects, clean CSV with quarantined rows removed, SQLite DB
from `sql/00_schema.sql`), `metrics` (all output CSVs + summary JSON),
`data_quality` (rules as code), `charts` (4 PNGs), `build_workbook`
(live-formula XLSX), `build_report` (PDF), then `checks` (independent
dict-loop + SQL + output reconciliation). The check count is written
back into the summary JSON and workbook/report are rebuilt so every
deliverable carries the same count.

## Files

- `data/raw/meter_readings_SAMPLE.csv` — 9,491 raw daily readings
  including 3 negative and 4 duplicate defect rows.
- `data/raw/sites_SAMPLE.csv` — site list with department allocation
  shares (one row per site-department).
- `data/raw/meters_SAMPLE.csv` — 26 meters.
- `data/processed/meter_readings_clean_SAMPLE.csv` — 9,484 clean
  readings; `noorgrid_SAMPLE.db` is rebuildable and not shipped.
- `outputs/` — `energy_summary_SAMPLE.json`, monthly/site/department/
  tariff/anomaly/baseline/savings/data-quality CSVs,
  `energy_workbook_SAMPLE.xlsx`, `energy_report_SAMPLE.pdf`, 4 charts.
- `sql/` — schema plus consumption/cost, allocation/baseline and
  anomaly queries that recompute the headlines from the DB.
- `docs/data_dictionary.md`, `docs/method.md` — field definitions and
  full method, assumptions and limitations.

## Verification

`src/checks.py` recomputes totals, every site-month row, site summary,
department allocation, tariff bands, baseline months and savings from
the clean CSV with its own tariff constants; executes the SQL files;
confirms planted anomalies are detected; checks workbook formulas are
live, PDF/charts exist, LICENSE is the canonical 270 bytes, and the
headline numbers in README/PACKAGE-NOTE/DOCUMENTATION match the
summary JSON. Hand-computed variant inputs cover cost, shift saving,
allocation and spike-boundary arithmetic.
