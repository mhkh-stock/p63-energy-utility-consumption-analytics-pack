"""Generate SAMPLE meter readings (seed 63) with openly planted patterns:
summer AC peak, weekend dip, S09 after-hours waste drift in H2, planted
spikes, a stuck meter, missing readings, negative + duplicate defects.
Raw CSV keeps defects; clean CSV quarantines negative/duplicate rows."""
import csv
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from energy_model import ROOT, SEED, SITES, YEAR, meters, reading_cost

RAW = ROOT / "data/raw"
PROC = ROOT / "data/processed"
SPIKES = {("S08-E1", "2025-03-14"): 2.4, ("S08-E1", "2025-08-02"): 2.1,
          ("S05-E1", "2025-06-21"): 2.6, ("S01-E1", "2025-11-09"): 2.2,
          ("S09-E1", "2025-07-18"): 1.9, ("S08-G1", "2025-02-11"): 2.3}
STUCK = ("S03-E1", date(2025, 5, 6), 10)          # 10 identical days
MISSING = {("S06-E1", "2025-04-03"), ("S06-E1", "2025-04-04"),
           ("S06-E1", "2025-04-05"), ("S02-W1", "2025-09-12"),
           ("S10-G1", "2025-01-19"), ("S10-G1", "2025-01-20")}
SEASON = [0.86, 0.88, 0.98, 1.08, 1.22, 1.34, 1.38, 1.36, 1.24, 1.08, 0.94, 0.87]


def generate():
    rng = np.random.default_rng(SEED)
    RAW.mkdir(parents=True, exist_ok=True)
    PROC.mkdir(parents=True, exist_ok=True)
    days = [date(YEAR, 1, 1) + timedelta(days=i) for i in range(365)]
    rows = []
    for s in SITES:
        sid, base, peak_share, gas, water = s[0], s[5], s[6], s[7], s[8]
        for d in days:
            wknd = 0.62 if d.weekday() >= 5 else 1.0
            if s[3] in ("Retail", "Warehouse"):
                wknd = 0.92 if d.weekday() >= 5 else 1.0
            seas = SEASON[d.month - 1]
            drift = 1.18 if (sid == "S09" and d >= date(2025, 7, 1)) else 1.0
            noise = float(rng.normal(1.0, 0.05))
            baseline = base * seas * wknd          # expected, no drift/noise
            kwh = baseline * drift * noise
            ps = min(0.65, max(0.1, peak_share + float(rng.normal(0, 0.02))))
            peak, off = kwh * ps, kwh * (1 - ps)
            rows.append([f"{sid}-E1", sid, "electricity", d.isoformat(),
                         round(peak, 2), round(off, 2), "",
                         round(kwh / 24 * float(rng.uniform(1.7, 2.1)), 1),
                         round(baseline, 2)])
            if gas:
                g_seas = 1.45 - 0.5 * (seas - 0.86)  # heating in winter
                vol = gas * g_seas * wknd * float(rng.normal(1.0, 0.06))
                rows.append([f"{sid}-G1", sid, "gas", d.isoformat(),
                             "", "", round(vol, 2), "",
                             round(gas * g_seas * wknd, 2)])
            if water:
                vol = water * (0.9 + 0.25 * (seas - 0.86)) * wknd \
                    * float(rng.normal(1.0, 0.07))
                rows.append([f"{sid}-W1", sid, "water", d.isoformat(),
                             "", "", round(vol, 2), "",
                             round(water * wknd, 2)])
    # planted spikes
    for r in rows:
        f = SPIKES.get((r[0], r[3]))
        if f:
            if r[2] == "electricity":
                r[4] = round(r[4] * f, 2); r[5] = round(r[5] * f, 2)
            else:
                r[6] = round(r[6] * f, 2)
    # stuck meter: identical electricity reading for 10 days
    stuck_val = None
    for r in rows:
        if r[0] == STUCK[0] and r[3] == STUCK[1].isoformat():
            stuck_val = (r[4], r[5])
    for r in rows:
        if r[0] == STUCK[0] and STUCK[1] <= date.fromisoformat(r[3]) \
                < STUCK[1] + timedelta(days=STUCK[2]):
            r[4], r[5] = stuck_val
    # missing readings: dropped from raw (expected-not-received)
    rows = [r for r in rows if (r[0], r[3]) not in MISSING]
    # defects: 3 negative rows + 4 exact duplicates appended
    defects = []
    for mid, dt in [("S04-E1", "2025-02-17"), ("S07-W1", "2025-10-05"),
                    ("S08-G1", "2025-12-01")]:
        src = next(r for r in rows if r[0] == mid and r[3] == dt)
        bad = list(src)
        if bad[2] == "electricity":
            bad[4], bad[5] = -abs(bad[4]), -abs(bad[5])
        else:
            bad[6] = -abs(bad[6])
        defects.append(bad)
    for mid, dt in [("S01-E1", "2025-03-03"), ("S05-E1", "2025-06-10"),
                    ("S09-E1", "2025-08-25"), ("S02-W1", "2025-05-15")]:
        defects.append(list(next(r for r in rows
                                 if r[0] == mid and r[3] == dt)))
    raw = rows + defects
    header = ["meter_id", "site_id", "utility", "reading_date", "peak_kwh",
              "offpeak_kwh", "volume_m3", "max_demand_kw", "baseline_units"]
    with open(RAW / "meter_readings_SAMPLE.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(raw)
    with open(RAW / "sites_SAMPLE.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "site_name", "city", "site_type", "area_sqm",
                    "department", "allocation_share"])
        for s in SITES:
            for dept, share in sorted(s[9].items()):
                w.writerow([s[0], s[1], s[2], s[3], s[4], dept, share])
    with open(RAW / "meters_SAMPLE.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["meter_id", "site_id", "utility"])
        w.writerows(meters())
    # clean = raw minus quarantined (negative values, duplicate meter+date)
    seen, clean, quarantined = set(), [], []
    for r in raw:
        vals = [float(r[i]) for i in (4, 5, 6) if r[i] != ""]
        key = (r[0], r[3])
        if any(v < 0 for v in vals) or key in seen:
            quarantined.append(r); continue
        seen.add(key); clean.append(r)
    with open(PROC / "meter_readings_clean_SAMPLE.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(clean)
    build_db(clean)
    return {"raw_rows": len(raw), "clean_rows": len(clean),
            "quarantined": len(quarantined), "missing": len(MISSING)}


def build_db(clean):
    db = PROC / "noorgrid_SAMPLE.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript((ROOT / "sql/00_schema.sql").read_text())
    for s in SITES:
        con.execute("INSERT INTO sites VALUES (?,?,?,?,?)",
                    (s[0], s[1], s[2], s[3], s[4]))
        for dept, share in s[9].items():
            con.execute("INSERT INTO site_departments VALUES (?,?,?)",
                        (s[0], dept, share))
    con.executemany("INSERT INTO meters VALUES (?,?,?)", meters())
    for r in clean:
        peak = float(r[4]) if r[4] != "" else 0.0
        off = float(r[5]) if r[5] != "" else 0.0
        vol = float(r[6]) if r[6] != "" else 0.0
        con.execute("INSERT INTO readings VALUES (?,?,?,?,?,?,?,?,?)",
                    (r[0], r[1], r[2], r[3], peak, off, vol,
                     float(r[7]) if r[7] != "" else None, float(r[8])))
        con.execute("INSERT INTO reading_costs VALUES (?,?)",
                    (r[0] + "|" + r[3],
                     round(reading_cost(r[2], peak, off, vol), 2)))
    con.commit(); con.close()


if __name__ == "__main__":
    print(generate())
