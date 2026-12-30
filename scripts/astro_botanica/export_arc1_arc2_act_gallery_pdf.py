#!/usr/bin/env python3
"""
Generate a 1-page printable 11" x 17" Tabloid Portrait Collector Contact Sheet /
Act Key-Art Gallery PDF showcasing all 105 widescreen (16:9) AI-illustrated Act
plates across completed Arc I (Vols. 01-15, 45 Acts) and Arc II (Vols. 16-35, 60 Acts).

Grid: 7 columns x 15 rows = 105 plates on a single crisp deep-space gallery sheet.

Output:
  exports/pdf/AstroBotanical_Arc1_Arc2_Act_Gallery_11x17.pdf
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
OUT_PDF = ROOT / "exports" / "pdf" / "AstroBotanical_Arc1_Arc2_Act_Gallery_11x17.pdf"


def load_act_reader(rel_path: str, max_px: int = 240) -> ImageReader | None:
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
        im.save(buf, format="JPEG", quality=82, optimize=True)
        buf.seek(0)
        return ImageReader(buf)


def main() -> int:
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    volumes = sorted(
        (v for v in corpus["volumes"] if 1 <= v["volume"] <= 35),
        key=lambda v: v["volume"],
    )

    acts = []
    for v in volumes:
        for a in sorted(v.get("acts") or [], key=lambda x: x.get("act_num", 0)):
            art = a.get("art") or {}
            if art.get("has_raster") and art.get("path"):
                acts.append((v, a, art["path"]))

    assert len(acts) == 105, f"Expected 105 Arc I-II raster act plates, found {len(acts)}"

    # 11" x 17" Tabloid Portrait
    W = 11.0 * inch
    H = 17.0 * inch
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(OUT_PDF), pagesize=(W, H))
    c.setTitle("AstroBotanical GeneLab — Arc I & Arc II Act Key-Art Gallery (105 Widescreen Plates)")
    c.setAuthor("Dr. Richard J. Barker · CoSE Science Comics / NASA OSDR")

    # Deep-space backdrop
    c.setFillColor(colors.HexColor("#060b16"))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # Outer accent border
    c.setStrokeColor(colors.HexColor("#38bdf8"))
    c.setLineWidth(1.6)
    c.roundRect(0.20 * inch, 0.20 * inch, W - 0.40 * inch, H - 0.40 * inch, 9, stroke=1, fill=0)

    # Header band
    hdr_h = 0.98 * inch
    hdr_y = H - 0.30 * inch - hdr_h
    c.setFillColor(colors.HexColor("#0f172a"))
    c.roundRect(0.32 * inch, hdr_y, W - 0.64 * inch, hdr_h, 7, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#10b981"))
    c.setLineWidth(1.1)
    c.roundRect(0.32 * inch, hdr_y, W - 0.64 * inch, hdr_h, 7, stroke=1, fill=0)

    c.setFillColor(colors.HexColor("#34d399"))
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(0.48 * inch, hdr_y + hdr_h - 0.20 * inch, "COSE SCIENCE COMICS  |  ASTROBOTANICAL GENELAB GRAPHICAL CATALOGUE  |  105 / 105 COMPLETE")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setFont("Helvetica-Bold", 17.5)
    c.drawString(0.48 * inch, hdr_y + hdr_h - 0.49 * inch, "ARC I & ARC II WIDESCREEN ACT KEY-ART GALLERY")

    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFont("Helvetica", 8.2)
    c.drawString(
        0.48 * inch,
        hdr_y + hdr_h - 0.69 * inch,
        "All 105 Widescreen 16:9 Chapter Frontispieces — Arc I: Orbital Foundations (Vols. 01-15, 45 Acts) + Arc II: Deep Space Agriculture (Vols. 16-35, 60 Acts)",
    )

    # Legend pills
    lx = 0.48 * inch
    ly = hdr_y + 0.11 * inch
    for label, col_hex in [
        ("ARC I · VOLS 01-15 (45 ACTS)", "#10b981"),
        ("ARC II · VOLS 16-35 (60 ACTS)", "#38bdf8"),
    ]:
        pw = c.stringWidth(label, "Helvetica-Bold", 6.5) + 16
        c.setFillColor(colors.HexColor("#1e293b"))
        c.setStrokeColor(colors.HexColor(col_hex))
        c.setLineWidth(0.9)
        c.roundRect(lx, ly, pw, 12, 6, stroke=1, fill=1)
        c.setFillColor(colors.HexColor(col_hex))
        c.circle(lx + 6, ly + 6, 2.2, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.setFont("Helvetica-Bold", 6.5)
        c.drawString(lx + 11, ly + 3.8, label)
        lx += pw + 8

    # 7 cols x 15 rows = 105 widescreen plates
    cols = 7
    rows = 15
    margin_x = 0.34 * inch
    grid_top = hdr_y - 0.14 * inch
    grid_bottom = 0.50 * inch
    avail_w = W - 2 * margin_x
    avail_h = grid_top - grid_bottom

    gap_x = 0.08 * inch
    gap_y = 0.08 * inch
    cell_w = (avail_w - (cols - 1) * gap_x) / cols
    cell_h = (avail_h - (rows - 1) * gap_y) / rows

    label_h = 0.16 * inch
    max_img_h = cell_h - label_h - 3
    img_w = min(cell_w - 4, max_img_h * (16.0 / 9.0))
    img_h = img_w * (9.0 / 16.0)

    rendered = 0
    for idx, (v, a, apath) in enumerate(acts):
        r = idx // cols
        col = idx % cols
        cx = margin_x + col * (cell_w + gap_x)
        cy_top = grid_top - r * (cell_h + gap_y)
        cy_bot = cy_top - cell_h

        acol = "#10b981" if v["volume"] <= 15 else "#38bdf8"

        c.setFillColor(colors.HexColor("#0f172a"))
        c.setStrokeColor(colors.HexColor(acol))
        c.setLineWidth(0.7)
        c.roundRect(cx, cy_bot, cell_w, cell_h, 3, stroke=1, fill=1)

        reader = load_act_reader(apath, max_px=240)
        if reader is not None:
            ix = cx + (cell_w - img_w) / 2.0
            iy = cy_top - 2 - img_h
            c.drawImage(reader, ix, iy, width=img_w, height=img_h, preserveAspectRatio=True, mask="auto")
            rendered += 1

        lbl = f"V{v['volume']:02d}·A{a['act_num']} ({v['accession']})"
        c.setFillColor(colors.HexColor(acol))
        c.setFont("Helvetica-Bold", 5.2)
        c.drawCentredString(cx + cell_w / 2.0, cy_bot + 3.2, lbl)

    # Footer bar
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.setFont("Helvetica-Bold", 7.0)
    c.drawString(
        0.36 * inch,
        0.30 * inch,
        "Dr. Richard J. Barker · Collaborative Science Environment (CoSE) · https://dr-richard-barker.github.io/Comics/",
    )
    c.setFillColor(colors.HexColor("#38bdf8"))
    c.drawRightString(
        W - 0.36 * inch,
        0.30 * inch,
        f"{rendered}/105 Widescreen AI Act Plates · Tabloid 11\"x17\" Print Edition",
    )

    c.showPage()
    c.save()
    size_mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"Generated {OUT_PDF.relative_to(ROOT)} (11x17 in, {rendered}/105 plates, {size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
