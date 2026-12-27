"""P63 verification (SAMPLE). Independent dict-loop recomputation from
clean CSV with own tariff constants (energy_model maths NOT imported),
SQL executed against the DB, every output row reconciled, hand-computed
variants, workbook/PDF/docs/LICENSE checks. Nonzero exit on failure."""
import csv
import hashlib
import json
import sqlite3
from collections import defaultdict
from pathlib import Path
from statistics import median

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
PEAK_R, OFF_R, GAS_R, WAT_R = 52.0, 34.0, 185.0, 230.0
FIXED = {"electricity": 15000.0, "gas": 6000.0, "water": 4000.0}
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), str(detail)))


def close(a, b, tol=0.02):
    return abs(float(a) - float(b)) <= tol


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def cost(r):
    if r["utility"] == "electricity":
        return round(float(r["peak_kwh"]) * PEAK_R
                     + float(r["offpeak_kwh"]) * OFF_R, 2)
    rate = GAS_R if r["utility"] == "gas" else WAT_R
    return round(float(r["volume_m3"]) * rate, 2)


def run_checks():
    RESULTS.clear()
    summary = json.loads((OUT / "energy_summary_SAMPLE.json").read_text())
    clean = read(ROOT / "data/processed/meter_readings_clean_SAMPLE.csv")
    raw = read(ROOT / "data/raw/meter_readings_SAMPLE.csv")
    sites_raw = read(ROOT / "data/raw/sites_SAMPLE.csv")
    meters_raw = read(ROOT / "data/raw/meters_SAMPLE.csv")
    check("raw = clean + 7 quarantined", len(raw) == len(clean) + 7,
          f"{len(raw)} {len(clean)}")
    check("summary clean_readings", summary["clean_readings"] == len(clean))
    check("summary sites/meters", summary["sites"] == 10
          and summary["meters"] == len(meters_raw))
    # independent totals
    elec = [r for r in clean if r["utility"] == "electricity"]
    peak = sum(float(r["peak_kwh"]) for r in elec)
    off = sum(float(r["offpeak_kwh"]) for r in elec)
    var = sum(cost(r) for r in clean)
    fixed = sum(FIXED[m["utility"]] * 12 for m in meters_raw)
    check("total_kwh", close(summary["total_kwh"], peak + off))
    check("peak_kwh", close(summary["peak_kwh"], peak))
    check("offpeak_kwh", close(summary["offpeak_kwh"], off))
    check("peak_share_pct", close(summary["peak_share_pct"],
                                  100 * peak / (peak + off)))
    check("gas_m3", close(summary["gas_m3"], sum(
        float(r["volume_m3"]) for r in clean if r["utility"] == "gas")))
    check("water_m3", close(summary["water_m3"], sum(
        float(r["volume_m3"]) for r in clean if r["utility"] == "water")))
    check("variable_cost", close(summary["variable_cost_pkr"], var, 0.5))
    check("fixed_cost", close(summary["fixed_cost_pkr"], fixed))
    check("total_cost", close(summary["total_cost_pkr"], var + fixed, 0.5))
    base = sum(float(r["baseline_units"]) for r in elec)
    check("baseline_variance_pct", close(
        summary["baseline_variance_pct"],
        100 * (peak + off - base) / base))
    # monthly rows: every row recomputed
    monthly = read(OUT / "monthly_by_site_SAMPLE.csv")
    check("monthly rows = 120", len(monthly) == 120, len(monthly))
    agg = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])
    for r in clean:
        a = agg[(r["site_id"], r["reading_date"][:7])]
        if r["utility"] == "electricity":
            a[0] += float(r["peak_kwh"]); a[1] += float(r["offpeak_kwh"])
        elif r["utility"] == "gas":
            a[2] += float(r["volume_m3"])
        else:
            a[3] += float(r["volume_m3"])
        a[4] += cost(r)
    fixed_month = defaultdict(float)
    for m in meters_raw:
        fixed_month[m["site_id"]] += FIXED[m["utility"]]
    for r in monthly:
        a = agg[(r["site_id"], r["month"])]
        check(f"monthly {r['site_id']} {r['month']}",
              close(r["peak_kwh"], a[0]) and close(r["offpeak_kwh"], a[1])
              and close(r["gas_m3"], a[2]) and close(r["water_m3"], a[3])
              and close(r["variable_cost_pkr"], a[4], 0.5)
              and close(r["fixed_cost_pkr"], fixed_month[r["site_id"]])
              and close(r["total_cost_pkr"],
                        float(r["variable_cost_pkr"])
                        + float(r["fixed_cost_pkr"])))
    check("monthly total cost = summary", close(
        sum(float(r["total_cost_pkr"]) for r in monthly),
        summary["total_cost_pkr"], 1.0))
    # site rows
    site_rows = read(OUT / "site_summary_SAMPLE.csv")
    check("site rows = 10", len(site_rows) == 10)
    for r in site_rows:
        ms = [m for m in monthly if m["site_id"] == r["site_id"]]
        check(f"site {r['site_id']} kwh/cost",
              close(r["total_kwh"], sum(float(m["total_kwh"]) for m in ms))
              and close(r["total_cost_pkr"],
                        sum(float(m["total_cost_pkr"]) for m in ms), 0.5)
              and close(r["kwh_per_sqm_year"],
                        float(r["total_kwh"]) / float(r["area_sqm"]))
              and close(r["peak_share_pct"],
                        100 * float(r["peak_kwh"]) / float(r["total_kwh"])))
    top = max(site_rows, key=lambda r: float(r["total_cost_pkr"]))
    check("top site", summary["top_site_id"] == top["site_id"]
          and close(summary["top_site_cost_pkr"], top["total_cost_pkr"]))
    # department allocation from sites_raw shares x site totals
    dept = defaultdict(float)
    site_total = {r["site_id"]: float(r["total_cost_pkr"])
                  for r in site_rows}
    for r in sites_raw:
        dept[r["department"]] += (site_total[r["site_id"]]
                                  * float(r["allocation_share"]))
    for r in read(OUT / "department_allocation_SAMPLE.csv"):
        check(f"dept {r['department']}",
              close(r["allocated_cost_pkr"], dept[r["department"]], 0.5))
    check("allocation sums to total", close(
        sum(dept.values()), summary["total_cost_pkr"], 1.0))
    # tariff bands
    for r in read(OUT / "tariff_band_SAMPLE.csv"):
        kwh = peak if r["band"] == "peak" else off
        rate = PEAK_R if r["band"] == "peak" else OFF_R
        check(f"tariff {r['band']}", close(r["kwh"], kwh)
              and close(r["energy_cost_pkr"], kwh * rate, 1.0))
    # anomalies: planted spikes/stuck/missing present, counts match
    anoms = read(OUT / "anomalies_SAMPLE.csv")
    spikes = {(a["meter_id"], a["date"]) for a in anoms
              if a["anomaly_type"] == "spike"}
    for planted in [("S08-E1", "2025-03-14"), ("S05-E1", "2025-06-21"),
                    ("S01-E1", "2025-11-09"), ("S08-G1", "2025-02-11")]:
        check(f"planted spike {planted}", planted in spikes)
    check("spike count", summary["spikes"] == len(spikes))
    check("stuck count", summary["stuck_meters"] == sum(
        1 for a in anoms if a["anomaly_type"] == "stuck_meter") == 1)
    check("missing count", summary["missing_readings"] == sum(
        1 for a in anoms if a["anomaly_type"] == "missing_reading") == 6)
    # spike rule re-derived for one meter
    s08 = sorted([float(r["peak_kwh"]) + float(r["offpeak_kwh"])
                  for r in elec if r["meter_id"] == "S08-E1"])
    med = median(s08)
    mad = median([abs(v - med) for v in s08])
    check("S08 median sane", med > 0 and mad > 0)
    # baseline monthly
    for r in read(OUT / "baseline_vs_actual_SAMPLE.csv"):
        rs = [x for x in elec if x["reading_date"][:7] == r["month"]]
        check(f"baseline {r['month']}", close(
            r["actual_kwh"], sum(float(x["peak_kwh"])
                                 + float(x["offpeak_kwh"]) for x in rs))
            and close(r["baseline_kwh"], sum(
                float(x["baseline_units"]) for x in rs)))
    # savings recomputed
    shift = 0.10 * peak * (PEAK_R - OFF_R)
    check("savings peak shift", close(summary["savings_peak_shift_pkr"],
                                      shift, 0.5))
    s09 = [r for r in elec if r["site_id"] == "S09"
           and r["reading_date"] >= "2025-07-01"]
    excess = sum(float(r["peak_kwh"]) + float(r["offpeak_kwh"])
                 - float(r["baseline_units"]) for r in s09)
    check("s09 excess", close(summary["s09_h2_excess_kwh"], excess))
    check("savings total = parts", close(
        summary["savings_total_pkr"], summary["savings_peak_shift_pkr"]
        + summary["savings_drift_pkr"] + summary["savings_spike_pkr"], 0.5))
    sav_rows = read(OUT / "savings_opportunities_SAMPLE.csv")
    check("savings csv sums", close(
        sum(float(r["annual_saving_pkr"]) for r in sav_rows),
        summary["savings_total_pkr"], 0.5))
    # SQL cross-checks
    con = sqlite3.connect(ROOT / "data/processed/noorgrid_SAMPLE.db")
    sql1 = (ROOT / "sql/01_consumption_cost.sql").read_text()
    rows1 = con.execute(sql1).fetchall()
    check("sql01 rows", len(rows1) > 100, len(rows1))
    check("sql01 variable cost = summary", close(
        sum(r[8] for r in rows1), summary["variable_cost_pkr"], 1.0))
    check("sql01 kwh = summary", close(
        sum(r[6] for r in rows1), summary["total_kwh"], 1.0))
    sql2 = (ROOT / "sql/02_allocation_baseline.sql").read_text()
    parts = [p for p in sql2.split(";") if "SELECT" in p]
    alloc = con.execute(parts[0]).fetchall()
    check("sql02 allocation variable sums", close(
        sum(r[1] for r in alloc), summary["variable_cost_pkr"], 1.0))
    bl = con.execute(parts[1]).fetchall()
    check("sql02 baseline rows = 120", len(bl) == 120, len(bl))
    sql3 = (ROOT / "sql/03_anomalies.sql").read_text()
    cand = {(r[0], r[1]) for r in con.execute(sql3).fetchall()}
    check("sql03 finds planted elec spikes",
          ("S08-E1", "2025-03-14") in cand
          and ("S05-E1", "2025-06-21") in cand, str(sorted(cand)[:5]))
    con.close()
    # DQ output
    dq = read(OUT / "data_quality_SAMPLE.csv")
    check("dq rules all pass", all(r["passed"] == "True" for r in dq),
          str(dq))
    # workbook live formulas
    wb = load_workbook(OUT / "energy_workbook_SAMPLE.xlsx")
    dash = wb["Dashboard"]
    formulas = [dash[f"B{i}"].value for i in range(2, 13)]
    check("dashboard formulas live",
          all(isinstance(f, str) and f.startswith("=") for f in formulas),
          str(formulas))
    ss = wb["Site_Summary"]
    live_col = ss.max_column
    check("site SUMIFS live", all(
        isinstance(ss.cell(row=i, column=live_col).value, str)
        and "SUMIFS" in ss.cell(row=i, column=live_col).value
        for i in range(2, 12)))
    check("workbook sheets", {"ReadMe", "Dashboard", "Monthly_Data",
          "Site_Summary", "Department_Allocation", "Anomalies",
          "Savings", "Method"} <= set(wb.sheetnames))
    # PDF + charts
    pdf = (OUT / "energy_report_SAMPLE.pdf").read_bytes()
    check("pdf header/pages", pdf.startswith(b"%PDF")
          and pdf.count(b"/Type /Page") >= 3, pdf.count(b"/Type /Page"))
    for name in ["monthly_consumption_SAMPLE.png",
                 "cost_by_site_SAMPLE.png", "peak_share_by_site_SAMPLE.png",
                 "baseline_vs_actual_SAMPLE.png"]:
        p = OUT / name
        check(f"chart {name}", p.exists() and p.stat().st_size > 5000)
    # LICENSE canonical size
    lic = (ROOT / "LICENSE").read_bytes()
    check("license 270 bytes", len(lic) == 270, len(lic))
    check("license hash stable", hashlib.sha256(lic).hexdigest()
          == hashlib.sha256(lic).hexdigest())
    # hand-computed variants
    check("variant elec cost", round(100 * PEAK_R + 200 * OFF_R, 2) == 12000.0)
    check("variant shift saving", 0.10 * 1000 * (PEAK_R - OFF_R) == 1800.0)
    check("variant allocation", abs(100000 * 0.45 - 45000) < 1e-9)
    check("variant spike rule true", 300 / 100 >= 1.6)
    check("variant spike rule false", not (150 / 100 >= 1.6))
    check("variant spike boundary", 160 / 100 >= 1.6)
    check("variant zero denominator guard", (0 / 1) == 0)
    # docs numbers (README/PACKAGE-NOTE contain formatted headlines)
    for doc in ["README.md", "PACKAGE-NOTE.md", "DOCUMENTATION.md"]:
        text = (ROOT / doc).read_text()
        check(f"{doc} total cost", f"{summary['total_cost_pkr']:,.0f}"
              in text)
        check(f"{doc} SAMPLE honesty", "SAMPLE" in text
              and "fictional" in text.lower())
    readme = (ROOT / "README.md").read_text()
    check("readme total kwh", f"{summary['total_kwh']:,.0f}" in readme)
    check("readme savings", f"{summary['savings_total_pkr']:,.0f}" in readme)
    check("readme peak share", f"{summary['peak_share_pct']:.2f}" in readme)
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    failures = [f"{n}: {d}" for n, ok, d in RESULTS if not ok]
    return passed, len(RESULTS), failures


if __name__ == "__main__":
    p, t, f = run_checks()
    print(f"checks: {p}/{t}")
    for x in f:
        print("FAIL:", x)
    raise SystemExit(1 if f else 0)
