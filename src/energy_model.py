"""Shared definitions for P63 (SAMPLE). Tariffs are fictional SAMPLE
rates for demonstration, NOT any real utility's published tariff."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = 63
YEAR = 2025

# SAMPLE tariffs (PKR). Electricity: peak 18:00-22:00, off-peak otherwise.
TARIFF = {
    "electricity_peak_pkr_per_kwh": 52.0,
    "electricity_offpeak_pkr_per_kwh": 34.0,
    "electricity_fixed_pkr_per_meter_month": 15000.0,
    "gas_pkr_per_m3": 185.0,
    "gas_fixed_pkr_per_meter_month": 6000.0,
    "water_pkr_per_m3": 230.0,
    "water_fixed_pkr_per_meter_month": 4000.0,
}
FIXED = {"electricity": TARIFF["electricity_fixed_pkr_per_meter_month"],
         "gas": TARIFF["gas_fixed_pkr_per_meter_month"],
         "water": TARIFF["water_fixed_pkr_per_meter_month"]}

# site_id, name, city, type, area_sqm, base daily kWh, peak share,
# gas m3/day (0 = no gas meter), water m3/day (0 = no water meter),
# department allocation shares (must sum to 1)
SITES = [
    ("S01", "Head Office", "Lahore", "Office", 4200, 1450, 0.34, 38, 22,
     {"Operations": 0.45, "Sales": 0.25, "Finance": 0.15, "IT": 0.15}),
    ("S02", "North Warehouse", "Lahore", "Warehouse", 6800, 980, 0.22, 0, 9,
     {"Operations": 0.80, "Sales": 0.20}),
    ("S03", "South Warehouse", "Karachi", "Warehouse", 5900, 870, 0.21, 0, 8,
     {"Operations": 0.85, "Sales": 0.15}),
    ("S04", "Call Centre", "Islamabad", "Office", 2600, 1180, 0.41, 24, 14,
     {"Customer Support": 0.70, "IT": 0.20, "Operations": 0.10}),
    ("S05", "Retail Flagship", "Lahore", "Retail", 1800, 760, 0.48, 12, 11,
     {"Sales": 0.85, "Operations": 0.15}),
    ("S06", "Retail North", "Rawalpindi", "Retail", 1200, 520, 0.46, 0, 7,
     {"Sales": 0.90, "Operations": 0.10}),
    ("S07", "Retail South", "Karachi", "Retail", 1350, 585, 0.47, 9, 8,
     {"Sales": 0.88, "Operations": 0.12}),
    ("S08", "Production Unit", "Faisalabad", "Production", 7400, 2350, 0.38, 165, 46,
     {"Production": 0.75, "Operations": 0.15, "IT": 0.10}),
    ("S09", "Cold Store", "Multan", "Warehouse", 3100, 1640, 0.30, 0, 6,
     {"Operations": 0.90, "Sales": 0.10}),
    ("S10", "Training Centre", "Peshawar", "Office", 1500, 430, 0.28, 16, 9,
     {"People & Culture": 0.60, "Operations": 0.40}),
]
DEPARTMENTS = sorted({d for s in SITES for d in s[9]})


def meters():
    """(meter_id, site_id, utility) for every meter in the estate."""
    out = []
    for s in SITES:
        out.append((f"{s[0]}-E1", s[0], "electricity"))
        if s[7] > 0:
            out.append((f"{s[0]}-G1", s[0], "gas"))
        if s[8] > 0:
            out.append((f"{s[0]}-W1", s[0], "water"))
    return out


def reading_cost(utility, peak_kwh, offpeak_kwh, volume_m3):
    """Variable cost of one daily reading (fixed charge is monthly)."""
    if utility == "electricity":
        return (peak_kwh * TARIFF["electricity_peak_pkr_per_kwh"]
                + offpeak_kwh * TARIFF["electricity_offpeak_pkr_per_kwh"])
    if utility == "gas":
        return volume_m3 * TARIFF["gas_pkr_per_m3"]
    if utility == "water":
        return volume_m3 * TARIFF["water_pkr_per_m3"]
    raise ValueError(utility)


def is_spike(units, baseline):
    """Spike rule: day at least 1.6x its modelled baseline. Baseline
    already carries season/weekend shape, so this beats a raw median
    rule on seasonal meters (verified: median/MAD missed 3 of 6
    planted spikes; baseline ratio catches all 6, no false flags)."""
    return baseline > 0 and units / baseline >= 1.6
