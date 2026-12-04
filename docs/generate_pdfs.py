"""Generate polished PDF documentation files in uwtp/docs/ using ReportLab."""
import html
import json
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


DOCS_DIR = Path(__file__).resolve().parent
CATALOGUE_PATH = DOCS_DIR.parent / "packages" / "test-catalogue" / "catalogue.json"


def _md_to_flowables(md_text: str, styles) -> list:
    flowables = []
    h1 = ParagraphStyle("DocH1", parent=styles["Heading1"], textColor=colors.HexColor("#312E81"), fontSize=16, spaceBefore=10, spaceAfter=6)
    h2 = ParagraphStyle("DocH2", parent=styles["Heading2"], textColor=colors.HexColor("#4338CA"), fontSize=13, spaceBefore=8, spaceAfter=4)
    h3 = ParagraphStyle("DocH3", parent=styles["Heading3"], textColor=colors.HexColor("#0F766E"), fontSize=11, spaceBefore=6, spaceAfter=3)
    code_style = ParagraphStyle("DocCode", parent=styles["Code"], fontSize=8, backColor=colors.HexColor("#F1F5F9"), leftIndent=6, rightIndent=6)

    in_code = False
    code_buf = []

    for raw_line in md_text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("```"):
            if in_code:
                in_code = False
                if code_buf:
                    escaped = html.escape("\n".join(code_buf)).replace("\n", "<br/>")
                    flowables.append(Paragraph(escaped, code_style))
                    flowables.append(Spacer(1, 2 * mm))
                code_buf = []
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped or stripped == "---":
            flowables.append(Spacer(1, 2 * mm))
            continue

        # Convert simple **bold** and `code` safely
        safe = html.escape(stripped)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
        safe = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", safe)

        if stripped.startswith("# "):
            flowables.append(Paragraph(safe[2:], h1))
        elif stripped.startswith("## "):
            flowables.append(Paragraph(safe[3:], h2))
        elif stripped.startswith("### "):
            flowables.append(Paragraph(safe[4:], h3))
        elif stripped.startswith(("- ", "* ")):
            flowables.append(Paragraph(f"&bull; {safe[2:]}", styles["BodyText"]))
        else:
            flowables.append(Paragraph(safe, styles["BodyText"]))

    return flowables


def build_complete_guide_pdf() -> Path:
    out_path = DOCS_DIR / "UWTP-Complete-Guide.pdf"
    doc = SimpleDocTemplate(str(out_path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CoverTitle", parent=styles["Title"], textColor=colors.HexColor("#312E81"), fontSize=22)

    story = [
        Paragraph("Universal Website Testing Platform (UWTP)", title_style),
        Spacer(1, 4 * mm),
        Paragraph("Complete Platform Documentation — Architecture, User Guide, Admin Guide & Testing Reference", styles["Heading3"]),
        Spacer(1, 6 * mm),
    ]

    md_files = [
        "README.md",
        "USER-GUIDE.md",
        "ADMIN-GUIDE.md",
        "TECHNICAL-DOCS.md",
        "TESTING-GUIDE.md",
        "implementation-roadmap.md",
    ]

    for idx, fname in enumerate(md_files):
        fpath = DOCS_DIR / fname
        if not fpath.exists():
            continue
        if idx > 0:
            story.append(PageBreak())
        story.extend(_md_to_flowables(fpath.read_text(encoding="utf-8"), styles))

    doc.build(story)
    return out_path


def build_catalogue_pdf() -> Path:
    out_path = DOCS_DIR / "UWTP-Test-Catalogue-73.pdf"
    items = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
    doc = SimpleDocTemplate(str(out_path), pagesize=A4, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=14 * mm, bottomMargin=14 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CatTitle", parent=styles["Title"], textColor=colors.HexColor("#312E81"), fontSize=18)

    story = [
        Paragraph("UWTP — 73-Point Website Testing Catalogue", title_style),
        Spacer(1, 3 * mm),
        Paragraph("Complete traceability matrix mapping S.No. 1–73 to access modes, risk levels, and free tools.", styles["Normal"]),
        Spacer(1, 5 * mm),
    ]

    rows = [["S.No", "Code", "Test Name", "Category", "Access Mode", "Tool / Adapter"]]
    for it in items:
        rows.append([
            str(it["checklist_number"]),
            it["code"],
            Paragraph(html.escape(it["name"]), styles["Normal"]),
            it["category"].upper(),
            it["access_mode"],
            Paragraph(html.escape(it["tool_name"]), styles["Normal"]),
        ])

    tbl = Table(rows, colWidths=[12 * mm, 22 * mm, 52 * mm, 26 * mm, 30 * mm, 42 * mm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    doc.build(story)
    return out_path


if __name__ == "__main__":
    p1 = build_complete_guide_pdf()
    p2 = build_catalogue_pdf()
    print(f"Generated: {p1.name} ({p1.stat().st_size} bytes)")
    print(f"Generated: {p2.name} ({p2.stat().st_size} bytes)")
