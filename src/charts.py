"""Charts for P63 (SAMPLE)."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from energy_model import ROOT

OUT = ROOT / "outputs"


def read(name):
    with open(OUT / name) as f:
        return list(csv.DictReader(f))


def build():
    monthly = read("monthly_by_site_SAMPLE.csv")
    sites = read("site_summary_SAMPLE.csv")
    base = read("baseline_vs_actual_SAMPLE.csv")
    months = sorted({r["month"] for r in monthly})
    kwh = [sum(float(r["total_kwh"]) for r in monthly
               if r["month"] == m) / 1000 for m in months]
    cost = [sum(float(r["total_cost_pkr"]) for r in monthly
                if r["month"] == m) / 1e6 for m in months]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar(months, kwh, color="#2e7d6b", label="Electricity (MWh)")
    ax2 = ax.twinx()
    ax2.plot(months, cost, color="#c0392b", marker="o",
             label="Total cost (PKR m)")
    ax.set_title("Monthly electricity and total utility cost (SAMPLE)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(OUT / "monthly_consumption_SAMPLE.png",
                                    dpi=150); plt.close(fig)

    sites_sorted = sorted(sites, key=lambda r: -float(r["total_cost_pkr"]))
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.barh([r["site_name"] for r in sites_sorted][::-1],
            [float(r["total_cost_pkr"]) / 1e6 for r in sites_sorted][::-1],
            color="#34558b")
    ax.set_xlabel("Total cost 2025 (PKR million)")
    ax.set_title("Utility cost by site (SAMPLE)")
    fig.tight_layout(); fig.savefig(OUT / "cost_by_site_SAMPLE.png",
                                    dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar([r["site_id"] for r in sites],
           [float(r["peak_share_pct"]) for r in sites], color="#e67e22")
    ax.set_ylabel("Peak share of kWh (%)")
    ax.set_title("Peak-tariff share by site — shift opportunity (SAMPLE)")
    fig.tight_layout(); fig.savefig(OUT / "peak_share_by_site_SAMPLE.png",
                                    dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot([r["month"] for r in base],
            [float(r["actual_kwh"]) / 1000 for r in base],
            marker="o", label="Actual MWh")
    ax.plot([r["month"] for r in base],
            [float(r["baseline_kwh"]) / 1000 for r in base],
            marker="s", label="Baseline MWh")
    ax.legend(); ax.tick_params(axis="x", rotation=45)
    ax.set_title("Electricity actual vs baseline (SAMPLE)")
    fig.tight_layout(); fig.savefig(OUT / "baseline_vs_actual_SAMPLE.png",
                                    dpi=150); plt.close(fig)
    return ["monthly_consumption_SAMPLE.png", "cost_by_site_SAMPLE.png",
            "peak_share_by_site_SAMPLE.png",
            "baseline_vs_actual_SAMPLE.png"]


if __name__ == "__main__":
    print(build())
