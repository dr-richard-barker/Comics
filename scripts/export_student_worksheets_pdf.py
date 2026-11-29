#!/usr/bin/env python3
"""
Exports a ready-to-photocopy 10-page 8.5" x 11" US Letter Portrait
Student Lab Worksheet Pack PDF — one structured NGSS mission investigation
worksheet per Flagship Graphic Novel (Vols. 01–10) of The CoSE Chronicles.

Output:
  exports/pdf/CoSE_Chronicles_Student_Lab_Worksheets.pdf
"""
from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_PATH = ROOT / "exports" / "pdf" / "CoSE_Chronicles_Student_Lab_Worksheets.pdf"

PAGE_W, PAGE_H = letter  # 612 x 792 pt
MARGIN_X = 28.0
MARGIN_Y = 24.0
LIVE_W = PAGE_W - 2 * MARGIN_X  # 556 pt
LIVE_H = PAGE_H - 2 * MARGIN_Y  # 744 pt

# Custom 4-column simulator data-table headers tailored to each volume's real variables
TABLE_HEADERS = {
    1: ("Trial / Gravity (g)", "Fan Airflow (m/s)", "Boundary Layer / O2-CO2 Effect", "Photosynthesis & Growth Result"),
    2: ("Gravity / Pressure", "LED Light Recipe", "Statolith / Diffusion Behavior", "Lunar GBC2 Design Takeaway"),
    3: ("OSDR Study / Cell Type", "Chromatin / Clock State", "Deconvolved Gene Pattern", "Why Single-Cell Resolution Matters"),
    4: ("Magnetic Field (uT)", "Radiation / Shielding", "Radical-Pair / ROS Response", "DNA Repair & Protection Insight"),
    5: ("Stress Trigger / Time", "Calcium / ROS Wave Speed", "Gene / Hormone Response", "Whole-Plant Alarm Conclusion"),
    6: ("LED Spectrum (R:B)", "Crop / Wild Ecotype", "Antioxidant / Root Observation", "Orbital Nutrition & Morale Impact"),
    7: ("Regolith / Ceramic Mix", "Myco / Microbe Partner", "Water Wick / Stress Signature", "Closed-Loop Soil Improvement"),
    8: ("Spaceflight Biomarker", "Crop / Countermeasure", "Mitochondrial / Muscle Trend", "Crew Health Protection Strategy"),
    9: ("Sample / Lighting Setup", "Calibration / AI Tool", "Measured Root or Color Metric", "Data Accuracy & Citizen-Science Note"),
    10: ("Artemis City Subsystem", "Resource Input / Flux", "14-Day Night Stress Bottleneck", "Closed-Loop Resilience Fix"),
}


def hex_color(h: str, alpha: float = 1.0) -> Color:
    h = h.lstrip("#")
    return Color(int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, alpha=alpha)


def register_fonts() -> None:
    for name, path in [
        ("SansBold", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        ("SansBlack", "/System/Library/Fonts/Supplemental/Arial Black.ttf"),
        ("Uni", "/Library/Fonts/Arial Unicode.ttf"),
    ]:
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont(name, path))


def draw_para_top(c: canvas.Canvas, text: str, style: ParagraphStyle, x: float, y_top: float, max_w: float) -> float:
    p = Paragraph(xml_escape(text), style)
    _, h = p.wrap(max_w, 300)
    p.drawOn(c, x, y_top - h)
    return h


def draw_lined_box(c: canvas.Canvas, x: float, y_top: float, w: float, num_lines: int, spacing: float = 19.5) -> float:
    """Draws a crisp photocopy-friendly lined writing box and returns its total height."""
    h = num_lines * spacing + 8.0
    c.setFillColor(hex_color("#FFFFFF"))
    c.setStrokeColor(hex_color("#94A3B8"))
    c.setLineWidth(0.85)
    c.roundRect(x, y_top - h, w, h, 4.5, fill=1, stroke=1)
    c.setStrokeColor(hex_color("#CBD5E1"))
    c.setLineWidth(0.7)
    for i in range(1, num_lines + 1):
        ly = y_top - 4.0 - i * spacing
        c.line(x + 8, ly, x + w - 8, ly)
    return h


def draw_section_head(c: canvas.Canvas, x: float, y: float, w: float, theme: str, num: str, title: str) -> float:
    c.setFillColor(hex_color(theme))
    c.roundRect(x, y - 14.5, 42, 14.5, 3, fill=1, stroke=0)
    c.setFillColor(hex_color("#FFFFFF"))
    c.setFont("SansBlack", 7.3)
    c.drawCentredString(x + 21, y - 10.2, num)

    c.setFillColor(hex_color("#0F172A"))
    c.setFont("SansBold", 9.2)
    c.drawString(x + 48, y - 10.5, title)

    c.setStrokeColor(hex_color(theme))
    c.setLineWidth(1.2)
    c.line(x, y - 17.5, x + w, y - 17.5)
    return 22.0


def draw_worksheet_page(c: canvas.Canvas, novel: dict, comics_by_id: dict) -> None:
    theme = novel["theme_color"]
    vol = novel["volume"]

    # Crisp white paper for clean B&W or color classroom photocopying
    c.setFillColor(hex_color("#FFFFFF"))
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Outer frame
    c.setStrokeColor(hex_color("#0F172A"))
    c.setLineWidth(1.2)
    c.rect(MARGIN_X, MARGIN_Y + 14, LIVE_W, LIVE_H - 14, fill=0, stroke=1)

    y = PAGE_H - MARGIN_Y
    ix = MARGIN_X + 12.0
    iw = LIVE_W - 24.0

    # 1. Mission Worksheet Masthead (54 pt)
    hdr_h = 54.0
    c.setFillColor(hex_color("#0F172A"))
    c.rect(MARGIN_X, y - hdr_h, LIVE_W, hdr_h, fill=1, stroke=0)
    c.setFillColor(hex_color(theme))
    c.rect(MARGIN_X, y - hdr_h, LIVE_W, 3.8, fill=1, stroke=0)

    # Volume Pill
    c.setFillColor(hex_color(theme))
    c.roundRect(ix, y - 42, 46, 30, 5, fill=1, stroke=0)
    c.setFillColor(hex_color("#FFFFFF"))
    c.setFont("SansBold", 6.8)
    c.drawCentredString(ix + 23, y - 21.5, "MISSION")
    c.setFont("SansBlack", 12.0)
    c.drawCentredString(ix + 23, y - 35.5, f"V{vol:02d}")

    c.setFillColor(hex_color("#94A3B8"))
    c.setFont("SansBold", 7.3)
    c.drawString(ix + 55, y - 14.5, f"THE COSE CHRONICLES · STUDENT LAB WORKSHEET  |  WORLDS: {' · '.join(novel['worlds']).upper()}")
    c.setFillColor(hex_color("#FFFFFF"))
    title_str = f"{novel['title']} — {novel['subtitle']}"
    t_size = 12.8
    while t_size > 9.2 and pdfmetrics.stringWidth(title_str, "SansBlack", t_size) > (iw - 62):
        t_size -= 0.4
    c.setFont("SansBlack", t_size)
    c.drawString(ix + 55, y - 30.5, title_str)
    c.setFillColor(hex_color("#CBD5E1"))
    c.setFont("Uni", 7.6)
    c.drawString(ix + 55, y - 44.5, f"NGSS Alignment: {novel['ngss']}   |   Perspective: {' + '.join(novel['perspectives'])}")
    y -= hdr_h + 10

    # 2. Student Name / Date / Class Fill-In Bar (22 pt)
    c.setFillColor(hex_color("#F8FAFC"))
    c.setStrokeColor(hex_color("#CBD5E1"))
    c.setLineWidth(0.8)
    c.roundRect(ix, y - 22, iw, 22, 4, fill=1, stroke=1)
    c.setFillColor(hex_color("#0F172A"))
    c.setFont("SansBold", 8.0)
    c.drawString(ix + 8, y - 14.2, "Name:")
    c.drawString(ix + 262, y - 14.2, "Date:")
    c.drawString(ix + 392, y - 14.2, "Class / Grade:")
    c.setStrokeColor(hex_color("#64748B"))
    c.setLineWidth(0.75)
    c.line(ix + 38, y - 15.5, ix + 252, y - 15.5)
    c.line(ix + 288, y - 15.5, ix + 382, y - 15.5)
    c.line(ix + 455, y - 15.5, ix + iw - 10, y - 15.5)
    y -= 31

    prompt_st = ParagraphStyle("pr", fontName="Uni", fontSize=8.0, leading=11.0, textColor=hex_color("#1E293B"))
    bold_st = ParagraphStyle("bd", fontName="SansBold", fontSize=7.8, leading=10.5, textColor=hex_color("#0F172A"))
    eq_st = ParagraphStyle("eq", fontName="Uni", fontSize=7.8, leading=10.4, textColor=hex_color("#0369A1"))

    # 3. PART 1 — PRE-LAB PREDICTION & HYPOTHESIS
    y -= draw_section_head(c, ix, y, iw, theme, "PART 1", "PRE-LAB PREDICTION & HYPOTHESIS (READ ACT I — PAGE 03)")
    lead_comic = comics_by_id.get(novel["source_comic_ids"][0], {})
    wonder_q = lead_comic.get("wonder_q") or novel["tagline"]
    h_p1 = draw_para_top(
        c,
        f"Driving Question: {wonder_q}  Write your testable prediction before launching the browser simulator:",
        prompt_st,
        ix,
        y,
        iw,
    )
    y -= h_p1 + 5
    y -= draw_lined_box(c, ix, y, iw, num_lines=3, spacing=18.5) + 12

    # 4. PART 2 — HANDS-ON SIMULATOR INVESTIGATION & DATA LOG
    y -= draw_section_head(c, ix, y, iw, theme, "PART 2", "LIVE BROWSER SIMULATOR INVESTIGATION & OBSERVATION LOG")
    p0_hud = novel["pages"][0]["data_hud"]
    sim_url = p0_hud["linked_url"]
    h_act = draw_para_top(c, f"Mission Protocol: {novel['mission_activity']}", prompt_st, ix, y, iw)
    y -= h_act + 3
    c.setFillColor(hex_color("#0369A1"))
    c.setFont("Uni", 7.5)
    c.drawString(ix, y - 8, f"Primary Live Tool: {sim_url}   (More tools on Page 07 of Vol. {vol:02d})")
    c.linkURL(sim_url, (ix, y - 11, ix + iw, y), relative=0)
    y -= 15

    # Structured 4-Column x 4-Row Data Table
    cols = TABLE_HEADERS[vol]
    col_ws = [iw * 0.21, iw * 0.21, iw * 0.29, iw * 0.29]
    th_h = 20.0
    tr_h = 23.0
    n_rows = 4

    # Table header row
    cx = ix
    for j, label in enumerate(cols):
        cw = col_ws[j]
        c.setFillColor(hex_color("#F1F5F9"))
        c.setStrokeColor(hex_color("#64748B"))
        c.setLineWidth(0.8)
        c.rect(cx, y - th_h, cw, th_h, fill=1, stroke=1)
        c.setFillColor(hex_color("#0F172A"))
        c.setFont("SansBold", 7.1)
        c.drawCentredString(cx + cw / 2.0, y - 13.0, label)
        cx += cw
    y -= th_h

    # 4 blank student recording rows
    for r in range(n_rows):
        cx = ix
        for j, cw in enumerate(col_ws):
            c.setFillColor(hex_color("#FFFFFF" if r % 2 == 0 else "#FAFAFA"))
            c.setStrokeColor(hex_color("#94A3B8"))
            c.setLineWidth(0.75)
            c.rect(cx, y - tr_h, cw, tr_h, fill=1, stroke=1)
            if j == 0:
                c.setFillColor(hex_color("#94A3B8"))
                c.setFont("Uni", 6.8)
                c.drawString(cx + 4, y - 10, f"Run {r + 1}:")
            cx += cw
        y -= tr_h
    y -= 12

    # 5. PART 3 — GOVERNING EQUATION & QUANTITATIVE EVIDENCE CHECK
    y -= draw_section_head(c, ix, y, iw, theme, "PART 3", "GOVERNING EQUATION & QUANTITATIVE EVIDENCE CHECK (SEE PAGE 06)")
    p2_hud = novel["pages"][2]["data_hud"]
    eq_a_txt = f"Equation A ({p0_hud['headline']}):  {p0_hud['equation']}   |   Benchmark: {p0_hud['metric']}"
    eq_b_txt = f"Equation B ({p2_hud['headline']}):  {p2_hud['equation']}   |   Benchmark: {p2_hud['metric']}"
    pa = Paragraph(xml_escape(eq_a_txt), eq_st)
    _, ha = pa.wrap(iw - 16, 200)
    pb = Paragraph(xml_escape(eq_b_txt), eq_st)
    _, hb = pb.wrap(iw - 16, 200)
    box_h = ha + hb + 13.0
    c.setFillColor(hex_color("#F8FAFC"))
    c.setStrokeColor(hex_color(theme))
    c.setLineWidth(1.0)
    c.roundRect(ix, y - box_h, iw, box_h, 4.5, fill=1, stroke=1)
    c.setFillColor(hex_color(theme))
    c.rect(ix, y - box_h, 4.0, box_h, fill=1, stroke=0)

    pa.drawOn(c, ix + 10, y - 4.5 - ha)
    pb.drawOn(c, ix + 10, y - 8.0 - ha - hb)
    y -= box_h + 6

    h_p3 = draw_para_top(
        c,
        "Evidence & Reasoning: Compare your simulator runs with the equations and NASA OSDR benchmarks above. Which variable caused the biggest change, and why?",
        prompt_st,
        ix,
        y,
        iw,
    )
    y -= h_p3 + 5
    p3_lines = 3 if box_h <= 42 else 2
    y -= draw_lined_box(c, ix, y, iw, num_lines=p3_lines, spacing=18.0) + 11

    # 6. PART 4 — NGSS SYNTHESIS: SPACE TO EARTH CONNECTION
    y -= draw_section_head(c, ix, y, iw, theme, "PART 4", f"EARTH-TO-SPACE SYNTHESIS & REFLECTION ({novel['ngss']})")
    h_p4 = draw_para_top(
        c,
        f"Key Idea: “{novel['take_home']}”  Explain how this discovery helps sustain life in space AND solves a real problem on Earth:",
        prompt_st,
        ix,
        y,
        iw,
    )
    y -= h_p4 + 5
    avail_lines = 3 if y - (MARGIN_Y + 46) >= 64 else 2
    y -= draw_lined_box(c, ix, y, iw, num_lines=avail_lines, spacing=18.5) + 7

    # 7. Student Mission Self-Check Bar anchored cleanly above footer
    chk_y = MARGIN_Y + 21.0
    c.setFillColor(hex_color("#F1F5F9"))
    c.setStrokeColor(hex_color("#CBD5E1"))
    c.setLineWidth(0.75)
    c.roundRect(ix, chk_y, iw, 18.0, 3.5, fill=1, stroke=1)
    c.setFillColor(hex_color("#0F172A"))
    c.setFont("SansBold", 7.0)
    c.drawString(ix + 8, chk_y + 6.0, "MISSION CHECKLIST:")
    checks = ["Read Graphic Novel", "Tested Live Simulator", "Logged 4 Trials", "Connected Equation", f"Earned Vol. {vol:02d} Stamp"]
    cx = ix + 96
    c.setFont("Uni", 7.0)
    for item in checks:
        c.setStrokeColor(hex_color("#475569"))
        c.setLineWidth(0.8)
        c.rect(cx, chk_y + 5.2, 7.2, 7.2, fill=0, stroke=1)
        c.setFillColor(hex_color("#1E293B"))
        c.drawString(cx + 10.5, chk_y + 6.0, item)
        cx += pdfmetrics.stringWidth(item, "Uni", 7.0) + 21.0

    # Bottom Page Folio
    c.setFillColor(hex_color("#64748B"))
    c.setFont("Uni", 7.0)
    c.drawString(MARGIN_X, MARGIN_Y + 3, f"The CoSE Chronicles · Student Lab Worksheet Pack · https://dr-richard-barker.github.io/Comics/")
    c.setFillColor(hex_color("#0F172A"))
    c.setFont("SansBlack", 8.0)
    c.drawRightString(MARGIN_X + LIVE_W, MARGIN_Y + 3, f"Worksheet {vol:02d} / 10")

    c.showPage()


def build_worksheets() -> Path:
    register_fonts()
    novels = json.loads((DATA_DIR / "graphic_novels.json").read_text(encoding="utf-8"))["novels"]
    comics_data = json.loads((DATA_DIR / "comics_catalog.json").read_text(encoding="utf-8"))["comics"]
    comics_by_id = {cm["id"]: cm for cm in comics_data}

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT_PATH), pagesize=letter)
    c.setTitle("The CoSE Chronicles — 10-Page Printable Student Lab Worksheets Pack (K-12 NGSS)")
    c.setAuthor("Dr. Richard J. Barker — Collaborative Science Environment (CoSE)")
    c.setSubject("10 Ready-to-Photocopy 8.5x11 Student Mission Lab Worksheets for Volumes 01-10")

    for n in novels:
        draw_worksheet_page(c, n, comics_by_id)

    c.save()
    return OUT_PATH


if __name__ == "__main__":
    out = build_worksheets()
    kb = out.stat().st_size / 1024.0
    print(f"[Student Worksheets PDF OK] -> {out.relative_to(ROOT)} (10 portrait 8.5x11 pages, {kb:.1f} KB)")
