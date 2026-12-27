"""Live-formula workbook for P63 (SAMPLE). Dashboard/Site formulas
reference the Monthly_Data sheet so edits flow through."""
import csv
import json

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from energy_model import ROOT

OUT = ROOT / "outputs"
HDR = PatternFill("solid", fgColor="1F4E5F")
HFONT = Font(color="FFFFFF", bold=True)


def read(name):
    with open(OUT / name) as f:
        return list(csv.reader(f))


def sheet(wb, title, rows, widths=None):
    ws = wb.create_sheet(title)
    for r in rows:
        ws.append([float(x) if _num(x) else x for x in r])
    for c in ws[1]:
        c.fill, c.font = HDR, HFONT
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, w in enumerate(widths or [18] * len(rows[0]), 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    return ws


def _num(x):
    try:
        float(x); return True
    except (TypeError, ValueError):
        return False


def build():
    summary = json.loads((OUT / "energy_summary_SAMPLE.json").read_text())
    wb = Workbook()
    ws = wb.active; ws.title = "ReadMe"
    ws["A1"] = "P63 Energy & Utility Consumption Analytics Pack (SAMPLE)"
    ws["A1"].font = Font(bold=True, size=14)
    for i, t in enumerate([
            "Client: NoorGrid Facilities — fictional, SAMPLE data (seed 63).",
            "Dashboard and Site_Summary cells are LIVE formulas over "
            "Monthly_Data; change a reading total and totals update.",
            "Tariffs are SAMPLE rates, not a real utility tariff.",
            f"Verification checks: {summary['verification_checks']} "
            "(src/checks.py)."], 3):
        ws[f"A{i}"] = t
    ws.column_dimensions["A"].width = 110

    monthly = read("monthly_by_site_SAMPLE.csv")
    md = sheet(wb, "Monthly_Data", monthly,
               [10, 20, 10, 13, 13, 13, 11, 11, 16, 14, 16, 14, 14])
    n = len(monthly)  # last data row
    dash = wb.create_sheet("Dashboard", 1)
    dash["A1"] = "Headline (live formulas, SAMPLE)"
    dash["A1"].font = Font(bold=True, size=13)
    items = [
        ("Total electricity kWh", f"=SUM(Monthly_Data!F2:F{n})"),
        ("Peak kWh", f"=SUM(Monthly_Data!D2:D{n})"),
        ("Off-peak kWh", f"=SUM(Monthly_Data!E2:E{n})"),
        ("Peak share %", "=IF(B2=0,0,100*B3/B2)"),
        ("Gas m3", f"=SUM(Monthly_Data!G2:G{n})"),
        ("Water m3", f"=SUM(Monthly_Data!H2:H{n})"),
        ("Variable cost PKR", f"=SUM(Monthly_Data!I2:I{n})"),
        ("Fixed cost PKR", f"=SUM(Monthly_Data!J2:J{n})"),
        ("Total cost PKR", f"=SUM(Monthly_Data!K2:K{n})"),
        ("Baseline kWh", f"=SUM(Monthly_Data!L2:L{n})"),
        ("Variance vs baseline %", "=IF(B11=0,0,100*(B2-B11)/B11)"),
    ]
    for i, (label, formula) in enumerate(items, 2):
        dash[f"A{i}"] = label; dash[f"B{i}"] = formula
        dash[f"B{i}"].number_format = '#,##0.00'
    dash.column_dimensions["A"].width = 28
    dash.column_dimensions["B"].width = 22

    sites = read("site_summary_SAMPLE.csv")
    ss = sheet(wb, "Site_Summary", sites)
    # live total-cost check column via SUMIFS over Monthly_Data
    ss.cell(row=1, column=len(sites[0]) + 1, value="live_total_cost_pkr")
    for i in range(2, len(sites) + 1):
        ss.cell(row=i, column=len(sites[0]) + 1,
                value=f"=SUMIFS(Monthly_Data!$K$2:$K${n},"
                      f"Monthly_Data!$A$2:$A${n},$A{i})")
    sheet(wb, "Department_Allocation",
          read("department_allocation_SAMPLE.csv"), [24, 22, 12])
    sheet(wb, "Anomalies", read("anomalies_SAMPLE.csv"),
          [12, 10, 13, 13, 17, 13, 18, 16])
    sheet(wb, "Savings", read("savings_opportunities_SAMPLE.csv"),
          [38, 70, 20])
    meth = wb.create_sheet("Method")
    for i, t in enumerate([
            "Method (SAMPLE) — see docs/method.md in the repo.",
            "Cost = peak kWh x PKR 52 + off-peak kWh x PKR 34 + gas m3 x "
            "185 + water m3 x 230 + fixed meter-month charges.",
            "Spike = day >= 1.6x its modelled baseline (season/weekend aware).",
            "Savings use stated assumptions; they are estimates, not "
            "guaranteed savings."], 1):
        meth[f"A{i}"] = t
    meth.column_dimensions["A"].width = 110
    path = OUT / "energy_workbook_SAMPLE.xlsx"
    wb.save(path)
    return path


if __name__ == "__main__":
    print(build())
