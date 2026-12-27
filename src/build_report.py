"""PDF report for P63 (SAMPLE) via reportlab."""
import csv
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, \
    Spacer, Table, TableStyle

from energy_model import ROOT

OUT = ROOT / "outputs"


def read(name):
    with open(OUT / name) as f:
        return list(csv.DictReader(f))


def tbl(header, rows):
    t = Table([header] + rows, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8)]))
    return t


def build():
    s = json.loads((OUT / "energy_summary_SAMPLE.json").read_text())
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(OUT / "energy_report_SAMPLE.pdf"),
                            pagesize=A4, topMargin=16 * mm,
                            bottomMargin=16 * mm)
    story = [Paragraph("P63 — Energy &amp; Utility Consumption "
                       "Analytics Pack (SAMPLE)", styles["Title"]),
             Paragraph("NoorGrid Facilities — fictional multi-site business. "
                       "Every number is computed from synthetic SAMPLE "
                       "meter data (seed 63); tariffs are SAMPLE rates, "
                       "not a real utility tariff. This is never claimed "
                       "as real client work.", styles["BodyText"]),
             Spacer(1, 6),
             Paragraph("Headlines", styles["Heading2"]),
             Paragraph(
                 f"2025 electricity {s['total_kwh']:,.0f} kWh "
                 f"(peak {s['peak_share_pct']:.2f}%), gas "
                 f"{s['gas_m3']:,.0f} m3, water {s['water_m3']:,.0f} m3. "
                 f"Total utility cost PKR {s['total_cost_pkr']:,.0f} "
                 f"(variable PKR {s['variable_cost_pkr']:,.0f} + fixed "
                 f"PKR {s['fixed_cost_pkr']:,.0f}). Largest site: "
                 f"{s['top_site_name']} at PKR "
                 f"{s['top_site_cost_pkr']:,.0f} "
                 f"({s['top_site_share_pct']:.2f}% of cost). "
                 f"Anomalies: {s['spikes']} spike days, "
                 f"{s['stuck_meters']} stuck meter, "
                 f"{s['missing_readings']} missing readings. "
                 f"Actual vs baseline {s['baseline_variance_pct']:+.2f}%. "
                 f"Savings opportunity PKR {s['savings_total_pkr']:,.0f} "
                 f"({s['savings_pct_of_total_cost']:.2f}% of cost) under "
                 f"the stated assumptions in docs/method.md. "
                 f"Verified by {s['verification_checks']} independent "
                 f"checks (src/checks.py).", styles["BodyText"]),
             Spacer(1, 6),
             Image(str(OUT / "monthly_consumption_SAMPLE.png"),
                   width=170 * mm, height=79 * mm),
             PageBreak(),
             Paragraph("Cost by site", styles["Heading2"])]
    sites = read("site_summary_SAMPLE.csv")
    story.append(tbl(["Site", "kWh", "Peak %", "Total cost PKR",
                      "PKR/sqm/yr"],
                     [[r["site_name"], f"{float(r['total_kwh']):,.0f}",
                       r["peak_share_pct"],
                       f"{float(r['total_cost_pkr']):,.0f}",
                       r["cost_pkr_per_sqm_year"]] for r in sites]))
    story += [Spacer(1, 6),
              Image(str(OUT / "cost_by_site_SAMPLE.png"),
                    width=170 * mm, height=83 * mm),
              PageBreak(),
              Paragraph("Department allocation &amp; savings",
                        styles["Heading2"])]
    dept = read("department_allocation_SAMPLE.csv")
    story.append(tbl(["Department", "Allocated PKR", "Share %"],
                     [[r["department"],
                       f"{float(r['allocated_cost_pkr']):,.0f}",
                       r["share_pct"]] for r in dept]))
    story.append(Spacer(1, 6))
    sav = read("savings_opportunities_SAMPLE.csv")
    story.append(tbl(["Opportunity", "Assumption", "Saving PKR/yr"],
                     [[r["opportunity"], r["assumption"],
                       f"{float(r['annual_saving_pkr']):,.0f}"]
                      for r in sav]))
    story += [Spacer(1, 6),
              Paragraph("Anomalies are flags for investigation, not proof "
                        "of fault. Savings are assumption-based "
                        "estimates, not guaranteed. Missing readings "
                        "are excluded from totals (not imputed), so "
                        "totals are slightly understated; quarantined "
                        "negative/duplicate rows are excluded and "
                        "counted in the data-quality output.",
                        styles["BodyText"]),
              Spacer(1, 6),
              Image(str(OUT / "baseline_vs_actual_SAMPLE.png"),
                    width=170 * mm, height=79 * mm)]
    doc.build(story)
    return OUT / "energy_report_SAMPLE.pdf"


if __name__ == "__main__":
    print(build())
