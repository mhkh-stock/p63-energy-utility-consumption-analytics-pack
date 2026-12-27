"""P63 metrics (SAMPLE): consumption, cost, allocation, anomalies,
baseline-vs-actual and savings opportunities from clean readings."""
import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from statistics import median

from energy_model import FIXED, ROOT, SITES, TARIFF, is_spike, meters, \
    reading_cost

OUT = ROOT / "outputs"
SITE = {s[0]: s for s in SITES}


def load_clean():
    with open(ROOT / "data/processed/meter_readings_clean_SAMPLE.csv") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["peak"] = float(r["peak_kwh"] or 0)
        r["off"] = float(r["offpeak_kwh"] or 0)
        r["vol"] = float(r["volume_m3"] or 0)
        r["units"] = r["peak"] + r["off"] if r["utility"] == "electricity" \
            else r["vol"]
        r["baseline"] = float(r["baseline_units"])
        r["cost"] = round(reading_cost(r["utility"], r["peak"], r["off"],
                                       r["vol"]), 2)
        r["month"] = r["reading_date"][:7]
    return rows


def write_csv(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def anomalies(rows):
    by_meter = defaultdict(list)
    for r in rows:
        by_meter[r["meter_id"]].append(r)
    out = []
    for mid, rs in sorted(by_meter.items()):
        rs.sort(key=lambda r: r["reading_date"])
        vals = [r["units"] for r in rs]
        med = median(vals)
        mad = median([abs(v - med) for v in vals])
        for r in rs:
            if is_spike(r["units"], r["baseline"]):
                out.append([mid, r["site_id"], r["utility"],
                            r["reading_date"], "spike", round(r["units"], 2),
                            round(med, 2), round(r["units"] / r["baseline"], 2)])
        run = 1
        for i in range(1, len(rs) + 1):
            if i < len(rs) and rs[i]["units"] == rs[i - 1]["units"]:
                run += 1
            else:
                if run >= 5:
                    out.append([mid, rs[i - 1]["site_id"],
                                rs[i - 1]["utility"],
                                rs[i - run]["reading_date"], "stuck_meter",
                                round(rs[i - 1]["units"], 2),
                                round(med, 2), run])
                run = 1
    # missing: expected meter-days not in clean data
    have = {(r["meter_id"], r["reading_date"]) for r in rows}
    for mid, sid, util in meters():
        d = date(2025, 1, 1)
        while d.year == 2025:
            if (mid, d.isoformat()) not in have:
                out.append([mid, sid, util, d.isoformat(),
                            "missing_reading", "", "", ""])
            d += timedelta(days=1)
    out.sort(key=lambda x: (x[4], x[0], x[3]))
    return out


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_clean()
    elec = [r for r in rows if r["utility"] == "electricity"]
    # monthly by site (all utilities) + fixed charges per meter-month
    monthly = {}
    for r in rows:
        k = (r["site_id"], r["month"])
        m = monthly.setdefault(k, dict(peak=0, off=0, gas=0, water=0,
                                       var=0, base=0))
        m["peak"] += r["peak"]; m["off"] += r["off"]; m["var"] += r["cost"]
        m["base"] += r["baseline"] if r["utility"] == "electricity" else 0
        if r["utility"] == "gas":
            m["gas"] += r["vol"]
        if r["utility"] == "water":
            m["water"] += r["vol"]
    fixed_site = defaultdict(float)
    for mid, sid, util in meters():
        fixed_site[sid] += FIXED[util] * 12
    mrows = []
    for (sid, month), m in sorted(monthly.items()):
        fixed = sum(FIXED[u] for _, s2, u in meters() if s2 == sid)
        mrows.append([sid, SITE[sid][1], month, round(m["peak"], 2),
                      round(m["off"], 2), round(m["peak"] + m["off"], 2),
                      round(m["gas"], 2), round(m["water"], 2),
                      round(m["var"], 2), fixed, round(m["var"] + fixed, 2),
                      round(m["base"], 2),
                      round(100 * (m["peak"] + m["off"] - m["base"])
                            / m["base"], 2) if m["base"] else 0])
    write_csv("monthly_by_site_SAMPLE.csv",
              ["site_id", "site_name", "month", "peak_kwh", "offpeak_kwh",
               "total_kwh", "gas_m3", "water_m3", "variable_cost_pkr",
               "fixed_cost_pkr", "total_cost_pkr", "baseline_kwh",
               "variance_vs_baseline_pct"], mrows)
    # site summary
    srows, site_tot = [], {}
    for s in SITES:
        sid = s[0]
        rs = [r for r in rows if r["site_id"] == sid]
        es = [r for r in rs if r["utility"] == "electricity"]
        kwh = sum(r["peak"] + r["off"] for r in es)
        peak = sum(r["peak"] for r in es)
        var = sum(r["cost"] for r in rs)
        total = var + fixed_site[sid]
        site_tot[sid] = dict(kwh=kwh, peak=peak, var=var, total=total)
        srows.append([sid, s[1], s[2], s[3], s[4], round(kwh, 2),
                      round(peak, 2), round(100 * peak / kwh, 2),
                      round(sum(r["vol"] for r in rs
                                if r["utility"] == "gas"), 2),
                      round(sum(r["vol"] for r in rs
                                if r["utility"] == "water"), 2),
                      round(var, 2), fixed_site[sid], round(total, 2),
                      round(kwh / s[4], 2), round(total / s[4], 2)])
    write_csv("site_summary_SAMPLE.csv",
              ["site_id", "site_name", "city", "site_type", "area_sqm",
               "total_kwh", "peak_kwh", "peak_share_pct", "gas_m3",
               "water_m3", "variable_cost_pkr", "fixed_cost_pkr",
               "total_cost_pkr", "kwh_per_sqm_year", "cost_pkr_per_sqm_year"],
              srows)
    # department allocation of total site cost (variable + fixed)
    dept = defaultdict(float)
    for s in SITES:
        for d, share in s[9].items():
            dept[d] += site_tot[s[0]]["total"] * share
    grand_total = sum(v["total"] for v in site_tot.values())
    drows = [[d, round(v, 2), round(100 * v / grand_total, 2)]
             for d, v in sorted(dept.items(), key=lambda x: -x[1])]
    write_csv("department_allocation_SAMPLE.csv",
              ["department", "allocated_cost_pkr", "share_pct"], drows)
    # tariff bands
    peak_kwh = sum(r["peak"] for r in elec)
    off_kwh = sum(r["off"] for r in elec)
    trows = [["peak", round(peak_kwh, 2),
              TARIFF["electricity_peak_pkr_per_kwh"],
              round(peak_kwh * TARIFF["electricity_peak_pkr_per_kwh"], 2)],
             ["offpeak", round(off_kwh, 2),
              TARIFF["electricity_offpeak_pkr_per_kwh"],
              round(off_kwh * TARIFF["electricity_offpeak_pkr_per_kwh"], 2)]]
    write_csv("tariff_band_SAMPLE.csv",
              ["band", "kwh", "rate_pkr_per_kwh", "energy_cost_pkr"], trows)
    # anomalies + baseline monthly estate
    anoms = anomalies(rows)
    write_csv("anomalies_SAMPLE.csv",
              ["meter_id", "site_id", "utility", "date", "anomaly_type",
               "units", "meter_median_units", "ratio_or_run_days"], anoms)
    brows = []
    for month in sorted({r["month"] for r in elec}):
        rs = [r for r in elec if r["month"] == month]
        act = sum(r["peak"] + r["off"] for r in rs)
        base = sum(r["baseline"] for r in rs)
        brows.append([month, round(act, 2), round(base, 2),
                      round(act - base, 2),
                      round(100 * (act - base) / base, 2)])
    write_csv("baseline_vs_actual_SAMPLE.csv",
              ["month", "actual_kwh", "baseline_kwh", "variance_kwh",
               "variance_pct"], brows)
    # savings opportunities (assumptions stated in docs/method.md)
    shift = 0.10 * peak_kwh * (TARIFF["electricity_peak_pkr_per_kwh"]
                                - TARIFF["electricity_offpeak_pkr_per_kwh"])
    s09 = [r for r in elec if r["site_id"] == "S09"
           and r["reading_date"] >= "2025-07-01"]
    s09_excess = sum((r["peak"] + r["off"]) - r["baseline"] for r in s09)
    s09_rate = (sum(r["cost"] for r in elec if r["site_id"] == "S09")
                / site_tot["S09"]["kwh"])
    drift_save = 0.50 * s09_excess * s09_rate
    spike_rows = [a for a in anoms if a[4] == "spike"]
    spike_excess_cost = 0.0
    for a in spike_rows:
        r = next(x for x in rows if x["meter_id"] == a[0]
                 and x["reading_date"] == a[3])
        unit_rate = r["cost"] / r["units"] if r["units"] else 0
        spike_excess_cost += (r["units"] - a[6]) * unit_rate
    spike_save = 0.50 * spike_excess_cost
    sav = [["Peak-to-off-peak shift",
            "Shift 10% of peak kWh to off-peak (scheduling/pre-cooling)",
            round(shift, 2)],
           ["After-hours waste fix (S09 Cold Store)",
            "Recover 50% of H2 excess over baseline at S09 blended rate",
            round(drift_save, 2)],
           ["Spike-day investigation",
            "Avoid 50% of spike-day excess-over-median cost",
            round(spike_save, 2)]]
    write_csv("savings_opportunities_SAMPLE.csv",
              ["opportunity", "assumption", "annual_saving_pkr"], sav)
    total_kwh = peak_kwh + off_kwh
    var_total = sum(r["cost"] for r in rows)
    fixed_total = sum(fixed_site.values())
    top_site = max(site_tot, key=lambda k: site_tot[k]["total"])
    summary = {
        "client_sample": "NoorGrid Facilities (fictional, SAMPLE)",
        "year": 2025, "sites": len(SITES), "meters": len(meters()),
        "clean_readings": len(rows),
        "total_kwh": round(total_kwh, 2), "peak_kwh": round(peak_kwh, 2),
        "offpeak_kwh": round(off_kwh, 2),
        "peak_share_pct": round(100 * peak_kwh / total_kwh, 2),
        "gas_m3": round(sum(r["vol"] for r in rows
                            if r["utility"] == "gas"), 2),
        "water_m3": round(sum(r["vol"] for r in rows
                              if r["utility"] == "water"), 2),
        "variable_cost_pkr": round(var_total, 2),
        "fixed_cost_pkr": round(fixed_total, 2),
        "total_cost_pkr": round(grand_total, 2),
        "top_site_id": top_site, "top_site_name": SITE[top_site][1],
        "top_site_cost_pkr": round(site_tot[top_site]["total"], 2),
        "top_site_share_pct": round(100 * site_tot[top_site]["total"]
                                    / grand_total, 2),
        "spikes": len(spike_rows),
        "stuck_meters": sum(1 for a in anoms if a[4] == "stuck_meter"),
        "missing_readings": sum(1 for a in anoms
                                if a[4] == "missing_reading"),
        "baseline_variance_pct": round(
            100 * (total_kwh - sum(r["baseline"] for r in elec))
            / sum(r["baseline"] for r in elec), 2),
        "s09_h2_excess_kwh": round(s09_excess, 2),
        "savings_peak_shift_pkr": round(shift, 2),
        "savings_drift_pkr": round(drift_save, 2),
        "savings_spike_pkr": round(spike_save, 2),
        "savings_total_pkr": round(shift + drift_save + spike_save, 2),
        "savings_pct_of_total_cost": round(
            100 * (shift + drift_save + spike_save) / grand_total, 2),
        "verification_checks": 0,
    }
    (OUT / "energy_summary_SAMPLE.json").write_text(
        json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(build())
