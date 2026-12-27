# P63 — Package Note (Fiverr-ready)

**Gig title:** I will build your energy & utility consumption analytics pack — cost by site/department, peak-tariff exposure, meter anomalies, baseline drift and savings opportunities, verified three ways

**What the client gets:** from their meter-reading exports and tariff
sheets: consumption and cost by site, month and department (with
allocation shares agreed with the client), peak-vs-off-peak exposure,
intensity per sqm, anomaly flags (spike days, stuck meters, missing
readings, quarantined defects), baseline-vs-actual drift, and a
savings-opportunity estimate with every assumption stated — as a
live-formula Excel workbook, a PDF report, tidy CSVs, SQL that
recomputes every headline, and a rerunnable pipeline with a
verification suite.

**Honest note (in the repo, stated plainly):** this is a sample
delivery on synthetic data — NoorGrid Facilities, a fictional
10-site Pakistani business, 9,484 clean daily readings from 26 meters
in 2025 (seed 63), planted patterns and SAMPLE tariffs stated openly.
The skill and method are real, the business is not. The sample proves
the method works: 4,116,027 kWh at 34.70% peak share, total cost
PKR 200,095,368 with Production Unit at 25.73%, 6 spike days, 1 stuck
meter and 6 missing readings flagged, Cold Store H2 drift of
61,814 kWh over baseline, and PKR 4,043,875/year savings opportunity
(2.02% of cost) under stated assumptions.

## Tiers (Hashir's band)

| Tier | Price | Delivery | Includes |
|---|---|---|---|
| Basic | $20 | 2 days | Consumption + cost by site/month from the client's meter export, tariff-band split, tidy CSVs, definitions sheet, reconciliation check |
| Standard | $65 | 4 days | Everything in Basic + department allocation, intensity per sqm, anomaly flags (spikes/stuck/missing), live-formula Excel workbook, PDF report + charts, SQL recomputation of headlines |
| Premium | $140 | 6 days | Everything in Standard + baseline-vs-actual drift analysis, savings-opportunity model with sensitivity-ready assumptions, data-quality rules as code, rerunnable pipeline + verification suite for monthly refresh, and 1 revision round |

**What's NOT included:** site energy audits or engineering advice;
utility bill disputes or supplier negotiation; access to metering
portals or credential handling — work runs on exports the client
shares. Savings figures are assumption-based estimates for
prioritisation, never guaranteed savings; anomaly flags need human
investigation before any conclusion about a meter or site.

**Delivery time note:** counts from the day the client shares the
meter exports, tariff sheets, site list with areas, and department
allocation shares — not from order placement.

**Proof this service works:** this repo's SAMPLE — raw = clean +
quarantined reconciles exactly, headlines recomputed independently by
dict-loop, SQL and pipeline, every site-month row and department
allocation checked, planted spikes/stuck/missing all detected,
workbook formulas live, headline numbers in the docs machine-checked
against the computed summary, data-quality rules as code over every
raw row.
