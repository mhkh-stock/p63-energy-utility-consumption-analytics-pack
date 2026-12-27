# Method (SAMPLE)

## Data generation (seed 63)

10 fictional sites, 26 meters, daily readings for 2025. Electricity
base load per site × seasonal factor (summer AC peak, 0.86–1.38) ×
weekend factor (0.62 offices/production, 0.92 retail/warehouse) ×
noise (5% sd), split into peak (18:00–22:00) and off-peak by a
site peak share. Gas is winter-heavy; water mildly summer-heavy.
Planted patterns: Cold Store (S09) +18% drift from 1 Jul 2025
(after-hours waste), 6 spike days (1.9–2.6×), South Warehouse
electricity meter stuck at one value for 10 days from 6 May 2025,
6 missing meter-days, 3 negative rows and 4 exact duplicate rows in
the raw file.

## Cleaning

Quarantine rule: a raw row is excluded from clean data if any
consumption value is negative or its meter+date was already seen
(first copy kept). Raw 9,491 = clean 9,484 + quarantined 7, checked
in `src/data_quality.py` and `src/checks.py`. Missing meter-days are
listed as anomalies and excluded from totals (no imputation), so
totals understate true consumption by roughly those 6 days.

## Cost model (SAMPLE tariffs)

Electricity peak PKR 52/kWh, off-peak PKR 34/kWh; gas PKR 185/m3;
water PKR 230/m3; fixed per meter-month: electricity 15,000, gas
6,000, water 4,000. Variable cost is rounded per reading to 2dp, then
summed — the same rule in Python, SQL (`reading_costs`) and checks.
These are demonstration rates, not a real utility tariff; a client
engagement substitutes contracted rates including demand charges,
fuel adjustments and taxes where they apply.

## Baseline and anomalies

Baseline units per meter-day = base load × seasonal × weekend factor
(no noise, no drift) — a transparent expected-consumption model, not
weather-normalised regression. Spike = actual ≥ 1.6× baseline. This
was chosen after testing: a median + MAD rule on raw daily totals
missed 3 of the 6 planted spikes because seasonality inflates MAD;
the baseline ratio catches all 6 with no false flags on this data.
Stuck meter = ≥5 consecutive identical daily totals. Missing =
expected meter-day absent from clean data.

## Allocation and intensity

Department cost = Σ site total cost × site department share (shares
stated per site, sum to 1). Intensity = annual kWh ÷ area sqm and
total cost ÷ area sqm. Allocation is only as good as the shares;
sub-metering beats shares where departments share a site.

## Savings assumptions (estimates, not guarantees)

1. Peak shift: move 10% of peak kWh to off-peak; saving =
   0.10 × peak kWh × (52 − 34).
2. Drift recovery: recover 50% of Cold Store H2 excess over baseline,
   valued at that site's blended electricity rate.
3. Spike avoidance: avoid 50% of spike-day excess-over-median cost.
Each lever needs operational validation (can load actually shift?
what caused the drift/spikes?) before being treated as a target.

## Limitations

Daily band-split data, not half-hourly intervals; no weather,
occupancy or production-volume normalisation; SAMPLE tariffs exclude
demand charges/taxes; anomaly flags are investigation prompts, not
proof of fault.
