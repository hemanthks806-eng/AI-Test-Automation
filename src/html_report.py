from datetime import datetime
from html import escape
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent.parent / "reports"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>System Validation Report</title>
<style>
body {{ font-family: "Segoe UI", Arial, sans-serif; color: #1f2933; max-width: 800px; margin: 32px auto; padding: 0 16px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 24px; }}
th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #d5dbe1; }}
td:nth-child(2) {{ overflow-wrap: anywhere; }}
th {{ background: #f1f4f7; }}
.PASS {{ color: #17663a; font-weight: bold; }}
.FAIL {{ color: #b3261e; font-weight: bold; }}
</style>
</head>
<body>
<h1>System Validation Report</h1>
<p>Run time: {run_time}</p>
<p>Overall result: <span class="{overall_status}">{overall_status}</span></p>
<p>Total checks: {total} | Passed: {passed} | Failed: {failed}</p>
<table>
<tr><th>Check</th><th>Value found</th><th>Result</th></tr>
{rows}
</table>
</body>
</html>
"""


def create_html_report(validator, results, report_dir=REPORT_DIR):
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)

    details = validator.get_details()
    rows = []
    for name, status in results.items():
        value = details[name] or "Not found"
        rows.append(
            f'<tr><td>{escape(name)}</td><td>{escape(value)}</td>'
            f'<td class="{status}">{status}</td></tr>'
        )

    passed = list(results.values()).count("PASS")
    now = datetime.now()
    page = PAGE.format(
        run_time=now.strftime("%d %b %Y, %H:%M:%S"),
        overall_status=validator.overall_status,
        total=len(results),
        passed=passed,
        failed=len(results) - passed,
        rows="\n".join(rows),
    )

    # the time in the name keeps the reports from earlier runs,
    # with microseconds so two runs in the same second do not overwrite each other
    report_file = report_dir / f"system_validation_{now:%Y-%m-%d_%H-%M-%S-%f}.html"
    report_file.write_text(page, encoding="utf-8")
    return report_file
