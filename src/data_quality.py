"""DQ rules as code over raw SAMPLE readings; defects are quarantined,
never silently dropped (counts reconcile raw = clean + quarantined)."""
import csv
from collections import Counter
from datetime import date, timedelta

from energy_model import ROOT, SITES, meters
from metrics import write_csv


def run():
    with open(ROOT / "data/raw/meter_readings_SAMPLE.csv") as f:
        raw = list(csv.DictReader(f))
    with open(ROOT / "data/processed/meter_readings_clean_SAMPLE.csv") as f:
        clean = list(csv.DictReader(f))
    keys = Counter(tuple(r.values()) for r in raw)
    neg = [r for r in raw if any(r[c] and float(r[c]) < 0
                                 for c in ("peak_kwh", "offpeak_kwh",
                                           "volume_m3"))]
    dup_extra = sum(v - 1 for v in keys.values() if v > 1)
    have = {(r["meter_id"], r["reading_date"]) for r in clean}
    expected = {(m, (date(2025, 1, 1) + timedelta(days=i)).isoformat())
                for m, _, _ in meters() for i in range(365)}
    missing = expected - have
    shares_ok = all(abs(sum(s[9].values()) - 1.0) < 1e-9 for s in SITES)
    rules = [
        ("raw = clean + quarantined",
         len(raw) == len(clean) + len(neg) + dup_extra,
         f"raw {len(raw)} clean {len(clean)} neg {len(neg)} dup {dup_extra}"),
        ("negative readings quarantined", len(neg) == 3, str(len(neg))),
        ("duplicate meter-days quarantined", dup_extra == 4, str(dup_extra)),
        ("missing meter-days identified", len(missing) == 6,
         str(len(missing))),
        ("no negative values in clean data",
         all(not r[c] or float(r[c]) >= 0 for r in clean
             for c in ("peak_kwh", "offpeak_kwh", "volume_m3")), ""),
        ("clean meter-days unique",
         len(have) == len(clean), f"{len(have)} vs {len(clean)}"),
        ("allocation shares sum to 1 per site", shares_ok, ""),
        ("all clean dates in 2025",
         all(r["reading_date"].startswith("2025-") for r in clean), ""),
        ("electricity rows have peak+offpeak, others volume",
         all((r["peak_kwh"] != "") == (r["utility"] == "electricity")
             for r in clean), ""),
    ]
    write_csv("data_quality_SAMPLE.csv", ["rule", "passed", "detail"],
              [[n, str(p), d] for n, p, d in rules])
    return rules


if __name__ == "__main__":
    print(run())
