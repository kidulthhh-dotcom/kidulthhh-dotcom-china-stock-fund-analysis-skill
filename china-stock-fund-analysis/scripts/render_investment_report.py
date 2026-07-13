#!/usr/bin/env python3
"""Render a structured investment-research JSON file as a polished A4 PDF."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    PageBreak,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0B1F33")
BLUE = colors.HexColor("#2474A6")
PALE_BLUE = colors.HexColor("#EAF2F8")
INK = colors.HexColor("#1F2933")
MUTED = colors.HexColor("#667788")
LINE = colors.HexColor("#D7E0E7")
RISK = colors.HexColor("#B5483A")
AMBER = colors.HexColor("#A66A13")
PAPER = colors.HexColor("#F6F8FA")


def register_font() -> str:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/simsun.ttc"),
    ]
    for path in candidates:
        if path.exists():
            pdfmetrics.registerFont(TTFont("ResearchCJK", str(path), subfontIndex=0))
            return "ResearchCJK"
    return "Helvetica"


def esc(value: object) -> str:
    text = str(value if value is not None else "")
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def styles(font: str):
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle("cover_title", parent=base["Title"], fontName=font, fontSize=25, leading=34, textColor=colors.white, alignment=TA_LEFT),
        "cover_sub": ParagraphStyle("cover_sub", parent=base["Normal"], fontName=font, fontSize=11, leading=18, textColor=colors.HexColor("#D9E7F2")),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName=font, fontSize=15, leading=21, spaceBefore=9, spaceAfter=7, textColor=NAVY),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName=font, fontSize=11, leading=16, spaceBefore=6, spaceAfter=4, textColor=BLUE),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontName=font, fontSize=9.2, leading=14.5, textColor=INK, spaceAfter=5),
        "small": ParagraphStyle("small", parent=base["BodyText"], fontName=font, fontSize=7.8, leading=11.5, textColor=MUTED),
        "callout": ParagraphStyle("callout", parent=base["BodyText"], fontName=font, fontSize=10, leading=15, textColor=NAVY),
        "table": ParagraphStyle("table", parent=base["BodyText"], fontName=font, fontSize=7.4, leading=10, textColor=INK),
        "table_head": ParagraphStyle("table_head", parent=base["BodyText"], fontName=font, fontSize=7.4, leading=10, textColor=colors.white, alignment=TA_CENTER),
        "center": ParagraphStyle("center", parent=base["BodyText"], fontName=font, fontSize=9, leading=13, alignment=TA_CENTER, textColor=INK),
    }


def p(value: object, style) -> Paragraph:
    return Paragraph(esc(value), style)


def section_title(number: str, title: str, st) -> Table:
    return Table(
        [[p(number, st["table_head"]), p(title, st["h1"])]],
        colWidths=[12 * mm, 164 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), BLUE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (0, 0), 3),
            ("RIGHTPADDING", (0, 0), (0, 0), 3),
            ("LEFTPADDING", (1, 0), (1, 0), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("LINEBELOW", (1, 0), (1, 0), 0.8, LINE),
        ]),
    )


def data_table(headers, rows, widths, st, align=None) -> Table:
    matrix = [[p(h, st["table_head"]) for h in headers]]
    matrix.extend([[p(cell, st["table"]) for cell in row] for row in rows])
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if align:
        for col, value in align.items():
            commands.append(("ALIGN", (col, 1), (col, -1), value))
    return Table(matrix, colWidths=widths, repeatRows=1, style=TableStyle(commands))


def footer(canvas, doc, report_date: str, font: str):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.setFont(font, 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 8 * mm, f"Research material - not investment advice | {report_date}")
    canvas.drawRightString(A4[0] - 18 * mm, 8 * mm, f"{doc.page}")
    canvas.restoreState()


def build(payload: dict, output: Path):
    font = register_font()
    st = styles(font)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(output), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=17 * mm, bottomMargin=18 * mm, title=str(payload.get("title", "Investment Research Report")), author=str(payload.get("author", "Research Assistant")))
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    report_date = str(payload.get("as_of", ""))
    doc.addPageTemplates(PageTemplate(id="research", frames=[frame], onPage=lambda c, d: footer(c, d, report_date, font)))

    story = []
    cover = Table([[p(payload.get("confidentiality", "For research discussion only"), st["small"])], [Spacer(1, 22 * mm)], [p(payload.get("title", "Investment Research Report"), st["cover_title"])], [p(payload.get("subtitle", "Evidence, capital flows and scenarios"), st["cover_sub"])], [Spacer(1, 18 * mm)], [p(f"Data cut-off  {payload.get('as_of', '-')}", st["cover_sub"])], [p(f"Prepared by  {payload.get('author', 'Research Assistant')}", st["cover_sub"])], [Spacer(1, 58 * mm)], [p("Independent framework | Source-backed | Scenario-led", st["cover_sub"])]], colWidths=[doc.width], rowHeights=[None, None, None, None, None, None, None, None, None], style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("BOX", (0, 0), (-1, -1), 0, NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 16 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 16 * mm), ("TOPPADDING", (0, 0), (-1, -1), 6 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 6 * mm), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [cover, PageBreak()]

    regime = payload.get("regime", {})
    story += [section_title("01", "Executive dashboard", st), Spacer(1, 5 * mm)]
    cards = [[p("MARKET REGIME", st["small"]), p("CONFIDENCE", st["small"]), p("RISK BIAS", st["small"])], [p(regime.get("label", "Not assessed"), st["center"]), p(regime.get("confidence", "Not assessed"), st["center"]), p(regime.get("risk_bias", "Not assessed"), st["center"])]]
    story += [Table(cards, colWidths=[doc.width / 3] * 3, style=TableStyle([("BACKGROUND", (0, 0), (-1, 0), PALE_BLUE), ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)])), Spacer(1, 4 * mm)]
    for i, item in enumerate(payload.get("key_conclusions", []), 1):
        story.append(Table([[p(f"{i:02d}", st["table_head"]), p(item, st["callout"])]], colWidths=[12 * mm, doc.width - 12 * mm], style=TableStyle([("BACKGROUND", (0, 0), (0, 0), BLUE), ("BACKGROUND", (1, 0), (1, 0), PAPER), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)])))
        story.append(Spacer(1, 2 * mm))
    indicators = payload.get("indicators", [])
    if indicators:
        story += [p("Key indicators", st["h2"]), data_table(["Indicator", "Value", "Change", "Signal"], [[x.get("name", ""), x.get("value", ""), x.get("change", ""), x.get("signal", "")] for x in indicators], [55 * mm, 38 * mm, 38 * mm, 45 * mm], st, {1: "RIGHT", 2: "RIGHT"})]

    drivers = payload.get("drivers", [])
    if drivers:
        story += [Spacer(1, 5 * mm), section_title("02", "Evidence and key drivers", st), Spacer(1, 3 * mm)]
        for item in drivers:
            block = [p(f"{item.get('title', 'Driver')}  |  {item.get('tag', 'Interpretation')}", st["h2"]), p(f"Evidence: {item.get('evidence', '')}", st["body"]), p(f"Causal chain: {item.get('chain', '')}", st["body"]), p(f"Implication: {item.get('implication', '')}", st["body"]), p(f"Invalidation: {item.get('invalidation', '')}", st["body"])]
            story += [KeepTogether(block), Spacer(1, 2 * mm)]

    flows = payload.get("flows", [])
    if flows:
        story += [section_title("03", "Capital-flow map", st), Spacer(1, 3 * mm), data_table(["Channel", "Direction", "Magnitude", "Data quality", "Interpretation"], [[x.get("channel", ""), x.get("direction", ""), x.get("magnitude", ""), x.get("quality", ""), x.get("interpretation", "")] for x in flows], [28 * mm, 24 * mm, 28 * mm, 28 * mm, 68 * mm], st)]

    scenarios = payload.get("scenarios", [])
    if scenarios:
        story += [Spacer(1, 5 * mm), section_title("04", "Scenario matrix", st), Spacer(1, 3 * mm), data_table(["Scenario", "Probability", "Triggers", "Market implications", "Invalidation"], [[x.get("name", ""), x.get("probability", ""), x.get("triggers", ""), x.get("implications", ""), x.get("invalidation", "")] for x in scenarios], [22 * mm, 24 * mm, 44 * mm, 48 * mm, 38 * mm], st)]

    risks = payload.get("risks", [])
    if risks:
        story += [Spacer(1, 5 * mm), section_title("05", "Risk dashboard", st), Spacer(1, 3 * mm), data_table(["Risk", "Severity", "Horizon", "Observable signal", "Review response"], [[x.get("risk", ""), x.get("severity", ""), x.get("horizon", ""), x.get("signal", ""), x.get("response", "")] for x in risks], [38 * mm, 20 * mm, 25 * mm, 55 * mm, 38 * mm], st)]

    sections = payload.get("sections", [])
    if sections:
        story += [Spacer(1, 5 * mm), section_title("06", "Detailed analysis", st), Spacer(1, 3 * mm)]
        for item in sections:
            story.append(p(item.get("title", "Analysis"), st["h2"]))
            story.extend(p(x, st["body"]) for x in item.get("paragraphs", []))
            story.extend(p(f"- {x}", st["body"]) for x in item.get("bullets", []))

    story += [Spacer(1, 6 * mm), section_title("07", "Sources, methodology and limitations", st), Spacer(1, 3 * mm)]
    sources = payload.get("sources", [])
    if sources:
        story.append(data_table(["ID", "Source", "Accessed", "URL"], [[x.get("id", ""), x.get("name", ""), x.get("accessed", ""), x.get("url", "")] for x in sources], [14 * mm, 45 * mm, 27 * mm, 90 * mm], st))
    for heading, key in [("Methodology", "methodology"), ("Limitations", "limitations")]:
        story.append(p(heading, st["h2"]))
        values = payload.get(key, []) or ["Not provided."]
        story.extend(p(f"- {x}", st["body"]) for x in values)
    story += [Spacer(1, 5 * mm), Table([[p("DISCLAIMER", st["table_head"]), p("This report is research material for human review. It is not investment advice, a solicitation, a guarantee of return, or a personalized trading instruction. Verify all data and suitability independently.", st["small"])]], colWidths=[28 * mm, doc.width - 28 * mm], style=TableStyle([("BACKGROUND", (0, 0), (0, 0), RISK), ("BACKGROUND", (1, 0), (1, 0), PAPER), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))]
    doc.build(story)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON report payload")
    parser.add_argument("--output", type=Path, required=True, help="Output PDF path")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    build(payload, args.output)
    print(args.output.resolve())


if __name__ == "__main__":
    main()
