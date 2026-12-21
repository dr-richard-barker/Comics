#!/usr/bin/env python3
"""
Generate a 1-page museum-grade 18" x 24" Collector Wall Poster PDF showcasing
all 90/90 AI-illustrated Tankobon covers of the AstroBotanical GeneLab Graphical
Catalogue in a 10-column x 9-row Arc-color-coded gallery grid.

Output:
  exports/pdf/AstroBotanical_GeneLab_90_Volume_Wall_Poster.pdf
"""
from __future__ import annotations

import io
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
CORPUS_PATH = ROOT / "data" / "astro_botanica" / "astro_botanica.json"
OUT_PDF = ROOT / "exports" / "pdf" / "AstroBotanical_GeneLab_90_Volume_Wall_Poster.pdf"

ARC_META = [
    (1, 15, "ARC I · FOUNDATIONS", "#10b981"),
    (16, 35, "ARC II · DEEP SPACE AG", "#38bdf8"),
    (36, 50, "ARC III · MULTI-OMICS", "#a855f7"),
    (51, 68, "ARC IV · FRONTIER CLIMAX", "#f59e0b"),
    (69, 90, "ARC V · SPECIAL CHRONICLES", "#f43f5e"),
]


def arc_color_for_vol(vol_num: int) -> str:
    for lo, hi, _, col in ARC_META:
        if lo <= vol_num <= hi:
            return col
    return "#10b981"


def load_cover_reader(rel_path: str, max_px: int = 280) -> ImageReader | None:
    fp = ROOT / rel_path
    if not fp.exists():
        return None
    with PILImage.open(fp) as im:
        im = im.convert("RGB")
        w, h = im.size
        if max(w, h) > max_px:
            scale = max_px / float(max(w, h))
            im = im.resize(
                (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
                PILImage.Resampling.LANCZOS,
            )
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=84, optimize=True)
        buf.seek(0)
        return ImageReader(buf)


def main() -> int:
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    volumes = sorted(corpus["volumes"], key=lambda v: v["volume"])
    assert len(volumes) == 90, f"Expected 90 volumes, found {len(volumes)}"

    W = 18.0 * inch
    H = 24.0 * inch
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(OUT_PDF), pagesize=(W, H))
    c.setTitle("AstroBotanical GeneLab Graphical Catalogue — Complete 90-Volume Collector Wall Poster")
    c.setAuthor("Dr. Richard J. Barker · CoSE Science Comics / NASA OSDR")

    # Deep-space background
    c.setFillColor(colors.HexColor("#060b16"))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # Subtle outer gold/emerald frame
    c.setStrokeColor(colors.HexColor("#10b981"))
    c.setLineWidth(2.2)
    c.roundRect(0.28 * inch, 0.28 * inch, W - 0.56 * inch, H - 0.56 * inch, 12, stroke=1, fill=0)

    # Header masthead band
    hdr_top = H - 0.44 * inch
    c.setFillColor(colors.HexColor("#0f172a"))
    c.roundRect(0.45 * inch, H - 1.88 * inch, W - 0.90 * inch, 1.44 * inch, 10, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#34d399"))
    c.setLineWidth(1.4)
    c.roundRect(0.45 * inch, H - 1.88 * inch, W - 0.90 * inch, 1.44 * inch, 10, stroke=1, fill=0)

    c.setFillColor(colors.HexColor("#34d399"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(0.72 * inch, hdr_top - 0.28 * inch, "COSE SCIENCE COMICS  |  NASA OPEN SCIENCE DATA REPOSITORY (OSDR)  |  90 / 90 COMPLETE EDITION")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setFont("Helvetica-Bold", 28)
    c.drawString(0.72 * inch, hdr_top - 0.72 * inch, "ASTROBOTANICAL GENELAB GRAPHICAL CATALOGUE")

    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFont("Helvetica", 12)
    c.drawString(
        0.72 * inch,
        hdr_top - 1.00 * inch,
        "All 90 Verified NASA OSDR Space Plant Biology Volumes (OSD-7 through OSD-971)  |  3,787 Biological Samples  |  274 Molecular Actors",
    )

    # Arc Legend pills along bottom of header band
    lx = 0.72 * inch
    ly = hdr_top - 1.30 * inch
    for lo, hi, label, col_hex in ARC_META:
        pill_text = f"{label} (Vols {lo:02d}-{hi:02d})"
        pw = c.stringWidth(pill_text, "Helvetica-Bold", 8.5) + 22
        c.setFillColor(colors.HexColor("#1e293b"))
        c.setStrokeColor(colors.HexColor(col_hex))
        c.setLineWidth(1.2)
        c.roundRect(lx, ly - 3, pw, 17, 8, stroke=1, fill=1)
        c.setFillColor(colors.HexColor(col_hex))
        c.circle(lx + 8, ly + 5.5, 3.2, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(lx + 15, ly + 2.5, pill_text)
        lx += pw + 10

    # 10 columns x 9 rows cover gallery
    cols = 10
    rows = 9
    margin_x = 0.48 * inch
    grid_top = H - 2.08 * inch
    grid_bottom = 0.78 * inch
    avail_w = W - 2 * margin_x
    avail_h = grid_top - grid_bottom

    gap_x = 0.14 * inch
    gap_y = 0.14 * inch
    cell_w = (avail_w - (cols - 1) * gap_x) / cols
    cell_h = (avail_h - (rows - 1) * gap_y) / rows

    label_h = 0.28 * inch
    max_img_h = cell_h - label_h - 4
    img_w = min(cell_w - 6, max_img_h * 0.75)
    img_h = img_w * (4.0 / 3.0)

    rendered = 0
    for idx, v in enumerate(volumes):
        r = idx // cols
        col = idx % cols
        cx = margin_x + col * (cell_w + gap_x)
        cy_top = grid_top - r * (cell_h + gap_y)
        cy_bot = cy_top - cell_h

        acol = arc_color_for_vol(v["volume"])

        # Card backing
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setStrokeColor(colors.HexColor(acol))
        c.setLineWidth(1.1)
        c.roundRect(cx, cy_bot, cell_w, cell_h, 5, stroke=1, fill=1)

        # Cover plate
        cov = v.get("cover") or {}
        if cov.get("has_raster") and cov.get("path"):
            reader = load_cover_reader(cov["path"], max_px=260)
            if reader is not None:
                ix = cx + (cell_w - img_w) / 2.0
                iy = cy_top - 3 - img_h
                c.drawImage(reader, ix, iy, width=img_w, height=img_h, preserveAspectRatio=True, mask="auto")
                rendered += 1

        # Caption strip
        vol_tag = f"V{v['volume']:02d} · {v['accession']}"
        title_clean = "".join(ch if ord(ch) < 128 else "-" for ch in str(v.get("title", "")))
        if len(title_clean) > 24:
            title_clean = title_clean[:23].rstrip() + "…"

        c.setFillColor(colors.HexColor(acol))
        c.setFont("Helvetica-Bold", 6.8)
        c.drawCentredString(cx + cell_w / 2.0, cy_bot + 11.5, vol_tag)

        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setFont("Helvetica", 5.6)
        c.drawCentredString(cx + cell_w / 2.0, cy_bot + 3.8, title_clean)

    # Footer bar
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(
        0.52 * inch,
        0.46 * inch,
        "Dr. Richard J. Barker · Collaborative Science Environment (CoSE) · Read All 90 Volumes Free at https://dr-richard-barker.github.io/Comics/",
    )
    c.setFillColor(colors.HexColor("#34d399"))
    c.drawRightString(
        W - 0.52 * inch,
        0.46 * inch,
        f"{rendered}/90 AI Tankobon Covers · NASA GeneLab / OSDR Verified",
    )

    c.showPage()
    c.save()
    size_mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"Generated {OUT_PDF.relative_to(ROOT)} (18x24 in, {rendered}/90 covers, {size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
