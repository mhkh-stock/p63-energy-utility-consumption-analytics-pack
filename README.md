# P63 — Energy & Utility Consumption Analytics Pack: what each site uses, what it costs, where it leaks

**Client (SAMPLE):** NoorGrid Facilities — fictional Pakistani
multi-site business (10 sites: offices, warehouses, retail, production,
cold store) · **Data:** 9,484 clean daily meter readings from 26 meters
(electricity peak/off-peak kWh, gas m3, water m3), Jan–Dec 2025 ·
**Status: SAMPLE delivery on DEMO data**
**Tools:** Python (pandas-free stdlib + numpy generation) · SQLite SQL ·
Excel live formulas · reportlab · matplotlib
**Deliverable:** consumption and cost by site/month/department,
peak-vs-off-peak tariff exposure, cost allocation, anomaly flags
(spikes, stuck meter, missing readings), baseline-vs-actual, and a
savings-opportunity estimate with stated assumptions — as CSVs +
summary JSON + `outputs/energy_workbook_SAMPLE.xlsx` (live-formula
dashboard) + `outputs/energy_report_SAMPLE.pdf` + 4 charts + a
rerunnable pipeline with an independent verification suite
(214 checks).

> ⚠️ **What this is and is not.** NoorGrid Facilities is a fictional
> company and every number comes from synthetic data (seed 63) with
> openly planted patterns: summer AC peak, weekend dip, retail peak
> exposure, an after-hours waste drift at the Cold Store in H2, 6 spike
> days, 1 stuck meter, 6 missing readings, and negative/duplicate
> defects that are quarantined. Tariffs are SAMPLE rates (peak
> PKR 52/kWh, off-peak PKR 34/kWh, gas PKR 185/m3, water PKR 230/m3
> plus fixed meter-month charges), **not** any real utility's tariff.
> This is never claimed as real client work. Savings are
> assumption-based estimates, not guaranteed savings.

Every headline is computed three ways — the Python pipeline, the SQL
in `sql/` run against the SQLite database, and a plain dict-loop
recomputation in `src/checks.py` — plus hand-computed variant inputs.

## Business question it answers

> "Which sites and departments drive our utility bill, how much are
> we paying for peak-tariff hours, which meters look wrong, are we
> drifting above baseline — and where is the realistic saving?"

## Findings (computed from the SAMPLE data)

- **Scale:** 2025 electricity **4,116,027 kWh** (peak 1,428,396 kWh,
  **34.70%** peak share; off-peak 2,687,631 kWh), gas 115,171 m3,
  water 45,308 m3. Total utility cost **PKR 200,095,368** — variable
  PKR 197,383,368 + fixed PKR 2,712,000.
- **Sites:** Production Unit (Faisalabad) is largest at
  PKR 51,489,873 (**25.73%** of cost), then Cold Store
  PKR 28,555,622 and Head Office PKR 25,776,520. Retail sites carry
  the highest peak exposure (Retail Flagship 48.04% peak, Retail
  South 46.95%, Retail North 45.69%) versus warehouses near 21–22%.
  Cold Store has the highest intensity at 228.32 kWh/sqm/year.
- **Departments (allocated):** Operations PKR 79,196,917 (39.58%),
  Sales PKR 45,805,170 (22.89%), Production PKR 38,617,405 (19.30%),
  then Customer Support, IT, People & Culture and Finance.
  Allocation uses the stated per-site department shares and sums
  exactly to the PKR 200,095,368 total.
- **Anomalies:** **6 spike days** (≥1.6x modelled baseline, e.g.
  Production Unit electricity 2025-03-14 at 5,912 kWh), **1 stuck
  meter** (South Warehouse electricity, 10 identical days from
  2025-05-06), **6 missing readings**. Raw data also held 3 negative
  and 4 duplicate rows — quarantined, counted, never silently
  dropped (raw 9,491 = clean 9,484 + quarantined 7).
- **Baseline vs actual:** estate electricity ran **+1.63%** above the
  modelled baseline. The Cold Store drift is the story: H2 excess
  **61,814 kWh** above baseline after its July step-up.
- **Savings opportunity:** **PKR 4,043,875/year (2.02% of cost)**
  under stated assumptions — peak-to-off-peak shift of 10% of peak
  kWh PKR 2,571,112; recovering 50% of Cold Store H2 excess
  PKR 1,216,249; avoiding 50% of spike-day excess PKR 256,513.

## Definitions that decide the numbers

Variable cost per reading = peak kWh × 52 + off-peak kWh × 34
(electricity), m3 × 185 (gas), m3 × 230 (water), rounded per reading;
fixed charges are per meter per month (electricity 15,000, gas 6,000,
water 4,000). Spike = day ≥ 1.6× its modelled baseline (baseline
carries season/weekend shape; a raw median rule missed planted spikes
on seasonal meters — see `docs/method.md`). Stuck = ≥5 consecutive
identical daily totals. Missing = expected meter-day with no clean
reading; missing days are excluded from totals, not imputed, so
totals are slightly understated. Department allocation = site total
cost × stated share. Full definitions: `docs/method.md`.

## Structure

```
data/raw/       SAMPLE meter readings (with defects) + sites + meters
data/processed/ clean readings CSV + SQLite DB (rebuildable)
sql/            00 schema, 01 consumption/cost, 02 allocation/baseline,
                03 anomalies
src/            energy_model, generate_data, metrics, data_quality,
                charts, build_workbook, build_report, checks, run_all
outputs/        summary JSON, CSVs, workbook, PDF report, 4 charts
docs/           data_dictionary.md, method.md
```

## How to rebuild

```bash
python src/run_all.py
```

Generates the SAMPLE data (seed 63), builds the SQLite database,
metrics, data-quality rules, charts, workbook and PDF, then runs the
independent verification suite and fails loudly on any mismatch.
Requires the packages in `requirements.txt` (SQLite is stdlib).

## Limitations

SAMPLE data and SAMPLE tariffs — a real engagement replaces both with
the client's meter exports and contracted tariff sheets. Daily
readings with peak/off-peak split, not half-hourly interval data, so
within-day load shifting is estimated at band level only. Baseline is
a transparent seasonal/weekend model, not weather-normalised
regression. Anomalies are investigation flags, not proof of fault or
theft. Savings depend entirely on the stated assumptions.
