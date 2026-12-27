"""Rebuild everything deterministically, then verify (P63 SAMPLE)."""
import json
from pathlib import Path

import build_report
import build_workbook
import charts
import checks
import data_quality
import generate_data
import metrics

ROOT = Path(__file__).resolve().parent.parent


def main():
    print("data:", generate_data.generate(), flush=True)
    metrics.build()
    dq = data_quality.run()
    print(f"data quality: {sum(1 for _, p, _ in dq if p)}/{len(dq)} "
          "rules pass", flush=True)
    print("charts:", charts.build(), flush=True)
    print("workbook:", build_workbook.build().name, flush=True)
    print("report:", build_report.build().name, flush=True)
    passed, total, failures = checks.run_checks()
    print(f"checks: {passed}/{total}")
    for f in failures:
        print("FAIL:", f)
    if failures:
        raise SystemExit(1)
    sp = ROOT / "outputs/energy_summary_SAMPLE.json"
    summary = json.loads(sp.read_text())
    summary["verification_checks"] = total
    sp.write_text(json.dumps(summary, indent=2) + "\n")
    build_workbook.build()
    build_report.build()
    passed, total, failures = checks.run_checks()
    print(f"final checks: {passed}/{total}")
    for f in failures:
        print("FAIL:", f)
    if failures:
        raise SystemExit(1)
    print(f"PASS {passed}/{total} checks | kWh "
          f"{summary['total_kwh']:,.0f} cost PKR "
          f"{summary['total_cost_pkr']:,.0f} savings PKR "
          f"{summary['savings_total_pkr']:,.0f}")


if __name__ == "__main__":
    main()
