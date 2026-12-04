"""Report generator supporting PDF, HTML, Markdown, CSV, and JSON exports."""
import csv
import html
import io
import json
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_report_payload(run: Any, executions: List[Any], findings: List[Any]) -> Dict[str, Any]:
    """Assemble normalized report dictionary."""
    executed = run.passed_count + run.failed_count
    pass_rate = round((run.passed_count / executed) * 100, 1) if executed > 0 else 0.0

    return {
        "run_id": run.id,
        "target_url": run.target_url,
        "environment": run.environment,
        "status": run.status.value if hasattr(run.status, "value") else str(run.status),
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "duration_seconds": run.duration_seconds,
        "coverage": {
            "total_selected": run.total_tests,
            "executed": executed,
            "passed": run.passed_count,
            "failed": run.failed_count,
            "blocked": run.blocked_count,
            "skipped": run.skipped_count,
            "inconclusive": run.inconclusive_count,
            "pass_rate_executed_percent": pass_rate,
        },
        "findings": [
            {
                "id": f.id,
                "title": f.title,
                "severity": f.severity.value if hasattr(f.severity, "value") else str(f.severity),
                "status": f.status.value if hasattr(f.status, "value") else str(f.status),
                "affected_url": f.affected_url,
                "description": f.description,
                "recommended_fix": f.recommended_fix,
            }
            for f in findings
        ],
        "executions": [
            {
                "checklist_number": ex.test_definition.checklist_number if ex.test_definition else None,
                "test_name": ex.test_definition.name if ex.test_definition else f"Test #{ex.test_definition_id}",
                "category": ex.test_definition.category.value if ex.test_definition and hasattr(ex.test_definition.category, "value") else "",
                "status": ex.status.value if hasattr(ex.status, "value") else str(ex.status),
                "score": ex.score,
                "tool_version": ex.tool_version,
                "error_message": ex.error_message,
            }
            for ex in executions
        ],
    }


def render_markdown_report(payload: Dict[str, Any]) -> str:
    cov = payload["coverage"]
    lines = [
        f"# UWTP Audit Report — {payload['target_url']}",
        "",
        f"- **Run ID:** `{payload['run_id']}`",
        f"- **Environment:** {payload['environment']}",
        f"- **Status:** {payload['status']}",
        f"- **Duration:** {payload.get('duration_seconds') or 0}s",
        "",
        "## Coverage Summary",
        "",
        "| Metric | Count |",
        "|---|---|",
        f"| Total Selected | {cov['total_selected']} |",
        f"| Executed (Passed + Failed) | {cov['executed']} |",
        f"| Passed | {cov['passed']} |",
        f"| Failed | {cov['failed']} |",
        f"| Blocked (Missing Auth/Tool/Approval) | {cov['blocked']} |",
        f"| Skipped (Manual) | {cov['skipped']} |",
        f"| Inconclusive | {cov['inconclusive']} |",
        f"| Pass Rate (Executed Only) | {cov['pass_rate_executed_percent']}% |",
        "",
        "## Findings",
        "",
    ]
    if not payload["findings"]:
        lines.append("No defects or warnings were recorded in this run.")
    else:
        for f in payload["findings"]:
            lines.append(f"### [{f['severity'].upper()}] {f['title']}")
            lines.append(f"- **URL:** {f['affected_url']}")
            lines.append(f"- **Status:** {f['status']}")
            lines.append(f"- **Description:** {f['description']}")
            if f.get("recommended_fix"):
                lines.append(f"- **Recommended Fix:** {f['recommended_fix']}")
            lines.append("")

    lines.extend(["## Test Execution Details", "", "| # | Test | Category | Status | Score | Tool |", "|---|---|---|---|---|---|"])
    for ex in payload["executions"]:
        lines.append(
            f"| {ex['checklist_number'] or '-'} | {ex['test_name']} | {ex['category']} | {ex['status']} | {ex['score'] if ex['score'] is not None else '-'} | {ex['tool_version'] or '-'} |"
        )
    return "\n".join(lines)


def render_html_report(payload: Dict[str, Any]) -> str:
    cov = payload["coverage"]
    rows = "".join(
        f"<tr><td>{ex['checklist_number'] or '-'}</td><td>{ex['test_name']}</td><td>{ex['category']}</td>"
        f"<td><span class='badge badge-{ex['status']}'>{ex['status']}</span></td>"
        f"<td>{ex['score'] if ex['score'] is not None else '-'}</td><td>{ex['tool_version'] or '-'}</td></tr>"
        for ex in payload["executions"]
    )
    findings_html = "".join(
        f"<div class='finding'><strong>[{f['severity'].upper()}] {f['title']}</strong><p>{f['description']}</p>"
        f"<p><em>Fix:</em> {f.get('recommended_fix') or 'Review manually'}</p></div>"
        for f in payload["findings"]
    ) or "<p>No findings recorded.</p>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>UWTP Report - {payload['target_url']}</title>
<style>
body {{ font-family: system-ui, -apple-system, sans-serif; margin: 32px; color: #0f172a; background: #f8fafc; }}
.card {{ background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
h1 {{ color: #312e81; margin-top: 0; }}
.grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.stat {{ background: #f1f5f9; padding: 14px; border-radius: 8px; text-align: center; }}
.stat .val {{ font-size: 24px; font-weight: 700; color: #4f46e5; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #e2e8f0; font-size: 13px; }}
th {{ background: #eef2ff; color: #312e81; }}
.badge {{ padding: 3px 8px; border-radius: 99px; font-size: 11px; font-weight: 600; text-transform: uppercase; }}
.badge-passed {{ background: #dcfce7; color: #166534; }}
.badge-failed {{ background: #fee2e2; color: #991b1b; }}
.badge-blocked {{ background: #fef3c7; color: #92400e; }}
.badge-skipped {{ background: #e2e8f0; color: #334155; }}
.finding {{ border-left: 4px solid #ef4444; padding: 10px 14px; margin: 10px 0; background: #fef2f2; border-radius: 4px; }}
</style></head><body>
<div class="card"><h1>UWTP Audit Report</h1>
<p><strong>Target:</strong> {payload['target_url']} | <strong>Environment:</strong> {payload['environment']} | <strong>Run ID:</strong> {payload['run_id']}</p>
<div class="grid">
  <div class="stat"><div class="val">{cov['passed']}</div><div>Passed</div></div>
  <div class="stat"><div class="val">{cov['failed']}</div><div>Failed</div></div>
  <div class="stat"><div class="val">{cov['blocked']}</div><div>Blocked</div></div>
  <div class="stat"><div class="val">{cov['pass_rate_executed_percent']}%</div><div>Executed Pass Rate</div></div>
</div></div>
<div class="card"><h2>Findings ({len(payload['findings'])})</h2>{findings_html}</div>
<div class="card"><h2>Test Executions ({len(payload['executions'])})</h2>
<table><thead><tr><th>#</th><th>Test</th><th>Category</th><th>Status</th><th>Score</th><th>Tool</th></tr></thead><tbody>{rows}</tbody></table>
</div></body></html>"""


def render_csv_findings(payload: Dict[str, Any]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Title", "Severity", "Status", "Affected URL", "Description", "Recommended Fix"])
    for f in payload["findings"]:
        writer.writerow([
            f["id"],
            f["title"],
            f["severity"],
            f["status"],
            f["affected_url"],
            f["description"],
            f.get("recommended_fix") or "",
        ])
    return buf.getvalue()


def render_pdf_report(payload: Dict[str, Any]) -> bytes:
    """Generate a clean, styled PDF audit report using ReportLab."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("UWTPTitle", parent=styles["Title"], textColor=colors.HexColor("#312E81"), fontSize=20)
    h2_style = ParagraphStyle("UWTPH2", parent=styles["Heading2"], textColor=colors.HexColor("#4338CA"), spaceBefore=12)

    cov = payload["coverage"]
    story = [
        Paragraph("Universal Website Testing Platform — Audit Report", title_style),
        Spacer(1, 4 * mm),
        Paragraph(f"<b>Target URL:</b> {payload['target_url']}", styles["Normal"]),
        Paragraph(f"<b>Run ID:</b> {payload['run_id']} &nbsp;|&nbsp; <b>Environment:</b> {payload['environment']} &nbsp;|&nbsp; <b>Status:</b> {payload['status']}", styles["Normal"]),
        Spacer(1, 6 * mm),
        Paragraph("Coverage Summary", h2_style),
    ]

    cov_table = Table([
        ["Total Selected", "Executed", "Passed", "Failed", "Blocked", "Skipped", "Pass Rate"],
        [
            str(cov["total_selected"]),
            str(cov["executed"]),
            str(cov["passed"]),
            str(cov["failed"]),
            str(cov["blocked"]),
            str(cov["skipped"]),
            f"{cov['pass_rate_executed_percent']}%",
        ],
    ], colWidths=[26 * mm, 22 * mm, 20 * mm, 20 * mm, 22 * mm, 22 * mm, 26 * mm])
    cov_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F8FAFC")),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(cov_table)
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph(f"Findings ({len(payload['findings'])})", h2_style))
    if not payload["findings"]:
        story.append(Paragraph("No defects or warnings were recorded in this run.", styles["Normal"]))
    else:
        for f in payload["findings"][:40]:
            story.append(Paragraph(f"<b>[{html.escape(f['severity'].upper())}] {html.escape(f['title'])}</b>", styles["Normal"]))
            story.append(Paragraph(f"URL: {html.escape(f['affected_url'] or '')} | Status: {html.escape(f['status'])}", styles["BodyText"]))
            story.append(Paragraph(f"{html.escape(f['description'])}", styles["BodyText"]))
            if f.get("recommended_fix"):
                story.append(Paragraph(f"<i>Recommended Fix:</i> {html.escape(f['recommended_fix'])}", styles["BodyText"]))
            story.append(Spacer(1, 3 * mm))

    story.append(Paragraph(f"Test Execution Breakdown ({len(payload['executions'])})", h2_style))
    exec_rows = [["#", "Test Name", "Category", "Status", "Score", "Tool"]]
    for ex in payload["executions"]:
        exec_rows.append([
            str(ex["checklist_number"] or "-"),
            Paragraph(html.escape(ex["test_name"][:42]), styles["Normal"]),
            html.escape(ex["category"]),
            html.escape(ex["status"].upper()),
            str(ex["score"] if ex["score"] is not None else "-"),
            Paragraph(html.escape((ex["tool_version"] or "-")[:22]), styles["Normal"]),
        ])
    exec_table = Table(exec_rows, colWidths=[12 * mm, 58 * mm, 26 * mm, 24 * mm, 16 * mm, 40 * mm], repeatRows=1)
    exec_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(exec_table)

    doc.build(story)
    return buf.getvalue()
