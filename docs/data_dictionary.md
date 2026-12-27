# Data dictionary (SAMPLE)

## data/raw/meter_readings_SAMPLE.csv (and clean copy in data/processed/)

| Field | Meaning |
|---|---|
| meter_id | e.g. S08-E1 (site-utility-number) |
| site_id | S01–S10 |
| utility | electricity / gas / water |
| reading_date | Daily reading date, 2025 |
| peak_kwh | Electricity 18:00–22:00 kWh (blank for gas/water) |
| offpeak_kwh | Electricity off-peak kWh (blank for gas/water) |
| volume_m3 | Gas/water volume (blank for electricity) |
| max_demand_kw | Daily max demand, electricity only (context; not billed in SAMPLE tariff) |
| baseline_units | Modelled expected units for that meter-day (kWh or m3) |

Raw file contains 3 negative and 4 duplicate defect rows; the clean
file excludes them (quarantined, counted in data-quality output).

## data/raw/sites_SAMPLE.csv
site_id, site_name, city, site_type, area_sqm, department,
allocation_share (shares per site sum to 1).

## data/raw/meters_SAMPLE.csv
meter_id, site_id, utility — 26 meters (10 electricity, 6 gas, 10 water).

## outputs/
- `energy_summary_SAMPLE.json` — headline numbers + verification count.
- `monthly_by_site_SAMPLE.csv` — 120 site-months: peak/off-peak/total
  kWh, gas/water m3, variable/fixed/total cost, baseline, variance %.
- `site_summary_SAMPLE.csv` — annual per site incl. peak share and
  kWh/cost per sqm.
- `department_allocation_SAMPLE.csv` — allocated cost + share %.
- `tariff_band_SAMPLE.csv` — peak/off-peak kWh, rate, energy cost.
- `anomalies_SAMPLE.csv` — spike / stuck_meter / missing_reading rows
  with units, meter median and ratio-to-baseline or run days.
- `baseline_vs_actual_SAMPLE.csv` — monthly estate kWh vs baseline.
- `savings_opportunities_SAMPLE.csv` — lever, assumption, PKR/year.
- `data_quality_SAMPLE.csv` — DQ rules, pass/fail, detail.
- `energy_workbook_SAMPLE.xlsx` — ReadMe, Dashboard (live formulas),
  Monthly_Data, Site_Summary (SUMIFS live check), Department_Allocation,
  Anomalies, Savings, Method.
- `energy_report_SAMPLE.pdf` + 4 PNG charts.
