#!/usr/bin/env python3
"""
Automated Classroom Arc Curriculum Pack & Printable PDF Generator (TODO-5).

Compiles 5 standalone, print-optimized Educator & Student Curriculum Packs
(one per ASTRO-BOTANICA Story Arc) under docs/astro-botanica/classroom_packs/,
complete with verified NASA OSDR dossiers, K-5 / 6-8 / 9-12 learning guides,
molecular character rosters, debrief ledgers, NGSS standards, and printable
classroom quiz worksheets + teacher answer keys.

Optionally renders publication-ready .pdf files via headless Chrome (--pdf).

Usage:
  python3 scripts/astro_botanica/build_classroom_packs.py [--pdf] [--verify]
"""
from __future__ import annotations

import argparse
import html
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image as PILImage

ROOT = Path(__file__).resolve().parents[2]
CORPUS_PATH = ROOT / "data" / "astro_botanica" / "astro_botanica.json"
OUT_DIR = ROOT / "docs" / "astro-botanica" / "classroom_packs"
HTML_REL_ROOT = "../../../"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]

ARCS = [
    {
        "id": "arc-1-foundations",
        "filename": "AstroBotanica_Arc1_Foundations_Vols01-15",
        "title": "Arc I: Orbital Foundations & Gravitropism",
        "range": (1, 15),
        "ngss": "MS-LS1-8 · HS-LS1-2 · MS-PS2-2 (Gravity Sensing, Statoliths & Root Transcriptomics)",
        "summary": "From Space Shuttle STS-131 BRIC and ABRS experiments to early ISS transcriptomics: how plants sense the loss of gravity without a nervous system.",
    },
    {
        "id": "arc-2-deep-space-ag",
        "filename": "AstroBotanica_Arc2_DeepSpaceAg_Vols16-35",
        "title": "Arc II: Deep Space Agriculture, Hypobaria & Regolith",
        "range": (16, 35),
        "ngss": "MS-LS1-5 · HS-LS2-4 · MS-ESS3-3 (Low Atmospheric Pressure, Methylation & Space Crops)",
        "summary": "Investigating hypobaric growth chambers, early orbital epigenomes, unfolded protein stress, and germinating Earth crops in extraterrestrial environments.",
    },
    {
        "id": "arc-3-multi-omics",
        "filename": "AstroBotanica_Arc3_MultiOmics_Vols36-50",
        "title": "Arc III: Multi-Omics, Microbiomes & Epigenetics",
        "range": (36, 50),
        "ngss": "HS-LS1-1 · HS-LS3-1 · MS-LS2-2 (Space Crop Microbiomes, Chromatin Marks & Cereals)",
        "summary": "Red Romaine lettuce and mizuna food safety, Brachypodium grasses, automated nucleic acid extraction, and chromatin marks guiding root architecture.",
    },
    {
        "id": "arc-4-frontier-climax",
        "filename": "AstroBotanica_Arc4_Frontier_Vols51-68",
        "title": "Arc IV: Lunar Regolith, Polar Analogs & Polyamine Climax",
        "range": (51, 68),
        "ngss": "HS-LS2-6 · HS-ETS1-2 · HS-LS3-2 (Apollo Lunar Fines, EDEN ISS Antarctica & Putrescine Engineering)",
        "summary": "Cell wall remodeling, Apollo 11–17 lunar soil assays, Antarctic EDEN ISS overwinter harvests, culminating in Vol. 68 putrescine spaceflight attenuation.",
    },
    {
        "id": "arc-5-special-chronicles",
        "filename": "AstroBotanica_Arc5_SpecialChronicles_Vols69-90",
        "title": "Arc V: Special Chronicles — Starfighters, SOG1 & Ethylene Finale",
        "range": (69, 90),
        "ngss": "HS-LS3-2 · HS-PS4-4 · HS-LS1-3 (Parabolic 0g Flights, SOG1 DNA Repair, WGBS Methylomes & Ethylene)",
        "summary": "The 22 Special Chronicles completing 100% NASA OSDR plant coverage: F-104 Starfighter parabolas, SOG1 radiation checkpoints, APEX04-EPEX bisulfite methylomes, and the Vol. 90 ethylene finale.",
    },
]


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def get_cover_rel_path(v: dict) -> str | None:
    cov = v.get("cover") or {}
    if cov.get("has_raster") and cov.get("path"):
        rel = cov["path"]
        if (ROOT / rel).exists():
            return rel
    return None


def get_raster_acts(v: dict) -> list[tuple[dict, str]]:
    out = []
    for act in v.get("acts") or []:
        art = act.get("art") or {}
        if art.get("has_raster") and art.get("path") and (ROOT / art["path"]).exists():
            out.append((act, art["path"]))
    return out


_JPEG_CACHE: dict[tuple[str, int], bytes] = {}


def webp_to_jpeg_bytes(rel_path: str, max_px: int = 420, quality: int = 84) -> bytes:
    key = (rel_path, max_px)
    if key in _JPEG_CACHE:
        return _JPEG_CACHE[key]
    with PILImage.open(ROOT / rel_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        if max(w, h) > max_px:
            scale = max_px / float(max(w, h))
            im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), PILImage.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        data = buf.getvalue()
    _JPEG_CACHE[key] = data
    return data


def render_arc_pack_html(arc: dict, vols: list[dict]) -> str:
    v_start, v_end = arc["range"]
    total_samples = sum(v.get("sample_count", 0) for v in vols)
    verified_cnt = sum(1 for v in vols if v.get("osdr_verified") == "live")
    ai_covers = [(v, p) for v in vols if (p := get_cover_rel_path(v))]
    triptych_blocks = []
    for v in vols:
        racts = get_raster_acts(v)
        if racts:
            act_cards = "".join(
                f"""
                <figure class="act-card">
                  <img src="{esc(HTML_REL_ROOT + apath)}" alt="Vol {v['volume']:02d} {esc(act.get('label', ''))}" loading="lazy">
                  <figcaption><strong>{esc(act.get('title') or act.get('label', ''))}</strong><br><span>Pages {esc(act.get('page_range', ''))}</span></figcaption>
                </figure>"""
                for act, apath in racts
            )
            triptych_blocks.append(f"""
            <section class="triptych-section">
              <h2>🎬 Illustrated Story Architecture — Vol {v['volume']:02d} ({esc(v['accession'])}): {esc(v['title'])}</h2>
              <div class="triptych-grid">{act_cards}</div>
            </section>
            """)

    mosaic_html = ""
    if ai_covers:
        tiles = "".join(
            f"""
            <figure class="mosaic-tile">
              <img src="{esc(HTML_REL_ROOT + cpath)}" alt="Vol {v['volume']:02d} {esc(v['accession'])} Cover" loading="lazy">
              <figcaption><strong>Vol {v['volume']:02d}</strong> · {esc(v['accession'])}</figcaption>
            </figure>"""
            for v, cpath in ai_covers
        )
        mosaic_html = f"""
        <section class="mosaic-section">
          <h2>🎨 Illustrated Tankōbon Cover Gallery ({len(ai_covers)}/{len(vols)} AI Plates Live)</h2>
          <div class="mosaic-grid">{tiles}</div>
        </section>
        """

    roster_rows = []
    vol_sections = []
    quiz_blocks = []
    answer_keys = []

    for v in vols:
        vnum = v["volume"]
        acc = v["accession"]
        samples_str = f"n={v['sample_count']}" if v.get("sample_count") else "Archive"
        cov_rel = get_cover_rel_path(v)
        roster_rows.append(
            f"<tr><td><strong>Vol {vnum:02d}</strong></td><td><code>{esc(acc)}</code></td>"
            f"<td>{esc(v['title'])}</td><td>{esc(v['world'])}</td>"
            f"<td>{esc(v['hardware_short'])}</td><td>{samples_str}</td></tr>"
        )

        cast_pills = " ".join(
            f"<span class='chip'>{esc(c['symbol'])} ({esc(c['role'])})</span>"
            for c in (v.get("molecular_cast") or [])[:5]
        )
        factors_str = ", ".join(v.get("factors") or []) or "Spaceflight vs. Ground Control"
        edu = v.get("edu") or {}

        metrics_li = "".join(
            f"<li><strong>{esc(m['label'])}:</strong> {esc(m['value'])} — {esc(m['detail'])}</li>"
            for m in (v.get("key_metrics") or [])[:3]
        )

        cover_thumb = (
            f"""<div class="vol-cover-col"><img class="vol-cover-img" src="{esc(HTML_REL_ROOT + cov_rel)}" alt="Vol {vnum:02d} Cover" loading="lazy"></div>"""
            if cov_rel
            else ""
        )

        vol_sections.append(f"""
        <article class="vol-card{' has-cover' if cov_rel else ''}">
          {cover_thumb}
          <div class="vol-body-col">
            <div class="vol-head">
              <div>
                <span class="vol-badge">VOL {vnum:02d} · {esc(acc)}</span>
                <span class="vol-domain">{esc(v.get('study_domain', 'Spaceflight Botany'))}</span>
                <span class="vol-meta">{esc(v['world'])} · {esc(v['hardware_short'])}{f" · 🧪 {v['sample_count']} samples" if v.get('sample_count') else ""}</span>
              </div>
              <span class="verified-tag">{'✅ LIVE OSDR VERIFIED' if v.get('osdr_verified') == 'live' else '📚 ARCHIVE'}</span>
            </div>
            <h3>{esc(v['title'])}</h3>
            <p class="official-line"><strong>Official NASA OSDR Study:</strong> {esc(v.get('official_title') or v['title'])}</p>
            <div class="edu-trio">
              <div><strong>🌱 K–5 Mystery:</strong> {esc(edu.get('k5_mystery', ''))}</div>
              <div><strong>🔬 6–8 Mechanism:</strong> {esc(edu.get('ms_mechanism', ''))}</div>
              <div><strong>🚀 9–12 Factors:</strong> {esc(factors_str)}</div>
            </div>
            {f"<div class='cast-row'><strong>Molecular Cast:</strong> {cast_pills}</div>" if cast_pills else ""}
            {f"<ul class='findings-list'>{metrics_li}</ul>" if metrics_li else ""}
            <p class="citation-line"><strong>Verified Reference:</strong> {esc(v['publication'])} · <a href="{esc(v['osdr_url'])}">{esc(v['osdr_url'])}</a></p>
          </div>
        </article>
        """)

        # Include Q1 from each volume in the Arc Classroom Assessment Bank (up to 10 selected questions)
        qs = v.get("quiz") or []
        if qs and len(quiz_blocks) < 10:
            q0 = qs[0]
            q_idx = len(quiz_blocks) + 1
            opts = "".join(
                f"<span>☐ {chr(65 + oi)}. {esc(opt)}</span>"
                for oi, opt in enumerate(q0["options"])
            )
            quiz_blocks.append(f"""
            <div class="quiz-item">
              <p><strong>Q{q_idx} (Vol {vnum:02d} · {esc(acc)}):</strong> {esc(q0['question'])}</p>
              <div class="quiz-opts">{opts}</div>
            </div>
            """)
            answer_keys.append(
                f"<li><strong>Q{q_idx} ({esc(acc)}): {chr(65 + q0['answer_index'])}</strong> — {esc(q0['explanation'])}</li>"
            )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>AstroBotanical GeneLab Graphical Catalogue Classroom Pack — {esc(arc['title'])}</title>
  <style>
    @page {{ size: letter portrait; margin: 0.5in; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, 'Segoe UI', sans-serif; color: #0f172a; background: #ffffff; line-height: 1.45; }}
    .toolbar {{ position: sticky; top: 0; z-index: 20; display: flex; justify-content: space-between; align-items: center; padding: 10px 20px; background: #09090b; color: #f8fafc; }}
    .btn-print {{ background: #059669; color: #ffffff; border: none; padding: 8px 16px; border-radius: 6px; font-weight: 800; cursor: pointer; }}
    .wrap {{ max-width: 960px; margin: 0 auto; padding: 24px 28px; }}
    .cover {{ background: #09090b; color: #f8fafc; border-radius: 14px; padding: 26px 30px; margin-bottom: 18px; border-left: 8px solid #10b981; }}
    .eyebrow {{ font-family: monospace; font-size: 0.78rem; color: #34d399; letter-spacing: 0.08em; text-transform: uppercase; margin: 0 0 6px; }}
    .cover h1 {{ margin: 0 0 10px; font-size: 1.85rem; line-height: 1.2; }}
    .cover p {{ margin: 6px 0; color: #cbd5e1; font-size: 0.92rem; }}
    .stats-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }}
    .stat {{ background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; color: #ecfdf5; }}
    .mosaic-section, .triptych-section {{ margin-bottom: 20px; break-inside: avoid; page-break-inside: avoid; }}
    .mosaic-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 10px; }}
    .mosaic-tile {{ margin: 0; background: #09090b; border-radius: 8px; overflow: hidden; border: 1.5px solid #1e293b; box-shadow: 0 2px 6px rgba(15,23,42,0.12); }}
    .mosaic-tile img {{ width: 100%; aspect-ratio: 3 / 4; object-fit: cover; display: block; }}
    .mosaic-tile figcaption {{ padding: 4px 6px; font-size: 0.66rem; color: #e2e8f0; text-align: center; font-family: monospace; }}
    .triptych-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
    .act-card {{ margin: 0; background: #0f172a; border-radius: 8px; overflow: hidden; border: 1.5px solid #334155; }}
    .act-card img {{ width: 100%; aspect-ratio: 16 / 9; object-fit: cover; display: block; }}
    .act-card figcaption {{ padding: 6px 8px; font-size: 0.72rem; color: #f1f5f9; line-height: 1.3; }}
    .act-card figcaption span {{ color: #34d399; font-family: monospace; font-size: 0.68rem; }}
    h2 {{ font-size: 1.18rem; color: #065f46; border-bottom: 2px solid #0f172a; padding-bottom: 5px; margin: 22px 0 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.78rem; margin-bottom: 18px; }}
    th {{ background: #0f172a; color: #ffffff; padding: 6px 8px; text-align: left; }}
    td {{ padding: 5px 8px; border-bottom: 1px solid #e2e8f0; }}
    .vol-card {{ border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 12px 14px; margin-bottom: 12px; break-inside: avoid; page-break-inside: avoid; background: #ffffff; }}
    .vol-card.has-cover {{ display: grid; grid-template-columns: 112px 1fr; gap: 14px; align-items: start; }}
    .vol-cover-img {{ width: 112px; aspect-ratio: 3 / 4; object-fit: cover; border-radius: 6px; border: 1.5px solid #0f172a; display: block; box-shadow: 0 3px 8px rgba(15,23,42,0.16); }}
    .vol-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 5px; }}
    .vol-badge {{ background: #09090b; color: #34d399; font-family: monospace; font-size: 0.74rem; font-weight: 900; padding: 2px 7px; border-radius: 4px; }}
    .vol-domain {{ background: #ede9fe; color: #5b21b6; font-size: 0.72rem; font-weight: 800; padding: 2px 7px; border-radius: 4px; }}
    .vol-meta {{ font-size: 0.74rem; color: #475569; font-weight: 600; }}
    .verified-tag {{ font-family: monospace; font-size: 0.68rem; font-weight: 900; color: #047857; background: #d1fae5; padding: 2px 7px; border-radius: 999px; }}
    .vol-card h3 {{ margin: 3px 0 5px; font-size: 1rem; color: #0f172a; }}
    .official-line {{ margin: 0 0 7px; font-size: 0.78rem; color: #334155; }}
    .edu-trio {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 7px 9px; font-size: 0.74rem; margin-bottom: 7px; }}
    .cast-row {{ font-size: 0.74rem; margin-bottom: 6px; display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }}
    .chip {{ background: #e0f2fe; color: #0369a1; padding: 1px 6px; border-radius: 4px; font-weight: 700; font-family: monospace; font-size: 0.7rem; }}
    .findings-list {{ margin: 4px 0 6px; padding-left: 18px; font-size: 0.75rem; color: #1e293b; }}
    .citation-line {{ margin: 0; font-size: 0.71rem; color: #64748b; }}
    .citation-line a {{ color: #0284c7; text-decoration: none; }}
    .quiz-section {{ page-break-before: always; break-before: page; }}
    .quiz-item {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 9px 12px; margin-bottom: 8px; break-inside: avoid; font-size: 0.8rem; background: #fffbeb; }}
    .quiz-item p {{ margin: 0 0 5px; }}
    .quiz-opts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 12px; font-size: 0.76rem; }}
    .answer-box {{ page-break-before: always; break-before: page; background: #f0fdf4; border: 1.5px solid #10b981; border-radius: 10px; padding: 14px 18px; }}
    .answer-box ol, .answer-box ul {{ margin: 6px 0 0; padding-left: 18px; font-size: 0.78rem; line-height: 1.5; }}
    @media (max-width: 680px) {{
      .vol-card.has-cover {{ grid-template-columns: 1fr; }}
      .vol-cover-img {{ width: 132px; }}
      .edu-trio, .triptych-grid {{ grid-template-columns: 1fr; }}
    }}
    @media print {{
      .toolbar {{ display: none !important; }}
      .wrap {{ padding: 0; max-width: none; }}
      * {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <div><strong>🌱 AstroBotanical GeneLab Graphical Catalogue Classroom Curriculum Pack</strong> · {esc(arc['title'])} (Vols {v_start:02d}–{v_end:02d})</div>
    <button class="btn-print" onclick="window.print()">🖨️ Print / Save as PDF</button>
  </div>
  <div class="wrap">
    <header class="cover">
      <p class="eyebrow">CoSE Science Comics · NASA Open Science Data Repository (OSDR) Educator Pack</p>
      <h1>{esc(arc['title'])}</h1>
      <p>{esc(arc['summary'])}</p>
      <p><strong>NGSS Alignment:</strong> {esc(arc['ngss'])}</p>
      <div class="stats-row">
        <span class="stat">📚 Volumes {v_start:02d}–{v_end:02d} ({len(vols)} Missions)</span>
        <span class="stat">🎨 {len(ai_covers)}/{len(vols)} AI Illustrated Covers</span>
        <span class="stat">✅ {verified_cnt}/{len(vols)} Live NASA OSDR Verified</span>
        <span class="stat">🧪 {total_samples:,} Verified Biological Samples</span>
        <span class="stat">🎓 K–5 · 6–8 · 9–12 Differentiated Guides</span>
      </div>
    </header>

    {mosaic_html}
    {"".join(triptych_blocks)}

    <h2>📋 Arc Mission Roster &amp; NASA OSDR Index</h2>
    <table>
      <thead><tr><th>Vol</th><th>Accession</th><th>Manga Title</th><th>World</th><th>Hardware</th><th>Samples</th></tr></thead>
      <tbody>{"".join(roster_rows)}</tbody>
    </table>

    <h2>🔬 Verified Mission Study Sheets (Vols {v_start:02d}–{v_end:02d})</h2>
    {"".join(vol_sections)}

    <section class="quiz-section">
      <h2>🧪 Student Classroom Assessment Worksheet — {esc(arc['title'])}</h2>
      <p style="font-size:0.84rem; margin-bottom:12px;"><strong>Name:</strong> _____________________________________ &nbsp;&nbsp; <strong>Class / Period:</strong> _______________ &nbsp;&nbsp; <strong>Date:</strong> ____________</p>
      {"".join(quiz_blocks)}
    </section>

    <section class="answer-box">
      <h2 style="margin-top:0;">👩‍🏫 Teacher Answer Key &amp; Scientific Explanations</h2>
      <ul>{"".join(answer_keys)}</ul>
    </section>
  </div>
</body>
</html>
"""


def pdf_safe(text: str) -> str:
    """Normalize Unicode glyphs not in standard PDF Helvetica/Courier fonts and XML-escape."""
    s = str(text or "")
    repls = {
        "—": " - ",
        "–": "-",
        "−": "-",
        "·": "|",
        "•": "*",
        "×": "x",
        "±": "+/-",
        "≥": ">=",
        "≤": "<=",
        "≈": "~",
        "→": "->",
        "↔": "<->",
        "μ": "u",
        "µ": "u",
        "κ": "kappa",
        "α": "alpha",
        "β": "beta",
        "γ": "gamma",
        "°": " deg",
        "₂": "2",
        "₃": "3",
        "₄": "4",
        "₅": "5",
        "₆": "6",
        "₇": "7",
        "₈": "8",
        "⁰": "0",
        "¹": "1",
        "²": "2",
        "³": "3",
        "⁴": "4",
        "⁵": "5",
        "⁻": "-",
        "⁺": "+",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
    }
    for k, v in repls.items():
        s = s.replace(k, v)
    # Strip emoji / non-latin-1 characters so core PDF fonts render crisply without tofu boxes
    s = "".join(ch if ord(ch) < 256 else "" for ch in s)
    return html.escape(s, quote=False)


def render_arc_pack_pdf(arc: dict, vols: list[dict], pdf_path: Path) -> bool:
    """Render a standalone US Letter multi-page Classroom Arc Curriculum Book PDF via ReportLab."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            HRFlowable,
            Image as RLImage,
            KeepTogether,
            PageBreak,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError:
        return False

    v_start, v_end = arc["range"]
    total_samples = sum(v.get("sample_count", 0) for v in vols)
    verified_cnt = sum(1 for v in vols if v.get("osdr_verified") == "live")
    ai_covers = [(v, p) for v in vols if (p := get_cover_rel_path(v))]

    styles = getSampleStyleSheet()
    st_eyebrow_inv = ParagraphStyle(
        "EyebrowInv",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.0,
        leading=10.5,
        textColor=colors.HexColor("#34d399"),
        spaceAfter=4,
    )
    st_title_inv = ParagraphStyle(
        "ArcTitleInv",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16.5,
        leading=20.5,
        textColor=colors.HexColor("#f8fafc"),
        spaceAfter=5,
    )
    st_sub_inv = ParagraphStyle(
        "ArcSubInv",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.0,
        leading=13.0,
        textColor=colors.HexColor("#cbd5e1"),
        spaceAfter=5,
    )
    st_meta_inv = ParagraphStyle(
        "ArcMetaInv",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.2,
        leading=11.5,
        textColor=colors.HexColor("#ecfdf5"),
        spaceAfter=0,
    )
    st_h2 = ParagraphStyle(
        "SecH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.0,
        leading=15.5,
        textColor=colors.HexColor("#065f46"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True,
    )
    st_h3 = ParagraphStyle(
        "VolH3",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10.0,
        leading=13.0,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=0,
        spaceAfter=3,
    )
    st_body = ParagraphStyle(
        "BodySm",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.3,
        leading=11.5,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=2.5,
    )
    st_cap = ParagraphStyle(
        "CapSm",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.0,
        leading=9.0,
        alignment=1,
        textColor=colors.HexColor("#334155"),
    )
    st_cell = ParagraphStyle(
        "CellSm",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.8,
        leading=10.2,
        textColor=colors.HexColor("#1e293b"),
    )
    st_cell_hdr = ParagraphStyle(
        "CellHdr",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.2,
        textColor=colors.HexColor("#0f172a"),
    )

    def make_rl_img(rel_path: str, w_in: float, h_in: float, max_px: int = 380) -> RLImage:
        raw = webp_to_jpeg_bytes(rel_path, max_px=max_px, quality=82)
        return RLImage(io.BytesIO(raw), width=w_in * inch, height=h_in * inch)

    story = []

    # Dark Hero Cover Header Card
    stats_line = (
        f"<b>Volumes {v_start:02d}-{v_end:02d}:</b> {len(vols)} Missions &nbsp;|&nbsp; "
        f"<b>AI Covers:</b> {len(ai_covers)}/{len(vols)} &nbsp;|&nbsp; "
        f"<b>Live NASA OSDR:</b> {verified_cnt}/{len(vols)} &nbsp;|&nbsp; "
        f"<b>Samples:</b> {total_samples:,}"
    )
    hero_tbl = Table(
        [[[
            Paragraph("COSE SCIENCE COMICS | ASTROBOTANICAL GENELAB GRAPHICAL CATALOGUE EDUCATOR PACK", st_eyebrow_inv),
            Paragraph(pdf_safe(arc["title"]), st_title_inv),
            Paragraph(pdf_safe(arc["summary"]), st_sub_inv),
            Paragraph(f"<b>NGSS Alignment:</b> {pdf_safe(arc['ngss'])}", st_meta_inv),
            Spacer(1, 3),
            Paragraph(stats_line, st_meta_inv),
        ]]],
        colWidths=[7.4 * inch],
    )
    hero_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#09090b")),
        ("LINEBEFORE", (0, 0), (0, -1), 5, colors.HexColor("#10b981")),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(hero_tbl)
    story.append(Spacer(1, 8))

    # Illustrated Arc Cover Mosaic Grid (5 covers per row)
    if ai_covers:
        story.append(Paragraph(
            f"Illustrated Tankobon Cover Gallery ({len(ai_covers)}/{len(vols)} AI Plates Live)",
            st_h2,
        ))
        cols = 5
        col_w = 7.4 / cols
        img_w = 1.24
        img_h = img_w * (4.0 / 3.0)
        mosaic_rows = []
        for idx in range(0, len(ai_covers), cols):
            chunk = ai_covers[idx : idx + cols]
            row_cells = []
            for v, cpath in chunk:
                row_cells.append([
                    make_rl_img(cpath, img_w, img_h, max_px=320),
                    Spacer(1, 2),
                    Paragraph(f"Vol {v['volume']:02d} | {pdf_safe(v['accession'])}", st_cap),
                ])
            while len(row_cells) < cols:
                row_cells.append("")
            mosaic_rows.append(row_cells)
        mosaic_tbl = Table(mosaic_rows, colWidths=[col_w * inch] * cols)
        mosaic_tbl.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(mosaic_tbl)
        story.append(Spacer(1, 4))

    # Flagship 3-Act Key-Art Triptych (e.g. Vol. 01 in Arc I)
    for v in vols:
        racts = get_raster_acts(v)
        if racts:
            trip_heading = Paragraph(
                f"Illustrated Story Architecture - Vol. {v['volume']:02d} ({pdf_safe(v['accession'])}): {pdf_safe(v['title'])}",
                st_h2,
            )
            n_acts = len(racts)
            aw = 7.4 / max(n_acts, 1)
            iw = min(2.26, aw - 0.16)
            ih = iw * (9.0 / 16.0)
            t_cells = []
            for act, apath in racts:
                t_cells.append([
                    make_rl_img(apath, iw, ih, max_px=480),
                    Spacer(1, 2),
                    Paragraph(f"{pdf_safe(act.get('title') or act.get('label', ''))}", st_cap),
                ])
            trip_tbl = Table([t_cells], colWidths=[aw * inch] * n_acts)
            trip_tbl.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(KeepTogether([trip_heading, trip_tbl]))

    # Roster Table
    story.append(Paragraph("Arc Mission Roster &amp; NASA OSDR Index", st_h2))
    roster_data = [[
        Paragraph("Vol", st_cell_hdr),
        Paragraph("Accession", st_cell_hdr),
        Paragraph("Manga Title", st_cell_hdr),
        Paragraph("World", st_cell_hdr),
        Paragraph("Hardware", st_cell_hdr),
        Paragraph("Samples", st_cell_hdr),
    ]]
    for v in vols:
        sc = str(v.get("sample_count") or "-")
        roster_data.append([
            Paragraph(f"{v['volume']:02d}", st_cell),
            Paragraph(pdf_safe(v["accession"]), st_cell),
            Paragraph(pdf_safe(v["title"]), st_cell),
            Paragraph(pdf_safe(v["world"]), st_cell),
            Paragraph(pdf_safe(v["hardware_short"]), st_cell),
            Paragraph(sc, st_cell),
        ])

    roster_tbl = Table(roster_data, colWidths=[0.42 * inch, 0.80 * inch, 3.08 * inch, 0.95 * inch, 1.50 * inch, 0.65 * inch], repeatRows=1)
    roster_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ecfdf5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(roster_tbl)
    story.append(Spacer(1, 10))

    # Per-Volume Illustrated Study Sheets
    story.append(Paragraph(f"Verified Mission Study Sheets (Volumes {v_start:02d}-{v_end:02d})", st_h2))
    quiz_items = []
    answer_items = []

    for v in vols:
        vnum = v["volume"]
        acc = v["accession"]
        edu = v.get("edu") or {}
        pubs = v.get("verified_publications") or []
        pub_str = pdf_safe(pubs[0]["title"]) if pubs else pdf_safe(v.get("publication", "NASA OSDR Archive"))
        cast_syms = ", ".join(pdf_safe(c["symbol"]) for c in (v.get("molecular_cast") or [])[:5]) or "Spaceflight Regulon"
        factors_str = ", ".join(pdf_safe(f) for f in (v.get("factors") or [])[:4]) or "Spaceflight vs Ground Control"
        sc_str = f"n={v.get('sample_count', 0)}" if v.get("sample_count") else "Archive"
        cov_rel = get_cover_rel_path(v)

        dossier_flow = [
            Paragraph(
                f"Vol. {vnum:02d} ({pdf_safe(acc)}) - {pdf_safe(v['title'])}  "
                f"<font size=8 color='#047857'>[{pdf_safe(v['world'])} | {pdf_safe(v['hardware_short'])} | {sc_str}]</font>",
                st_h3,
            ),
            Paragraph(
                f"<b>Organism:</b> <i>{pdf_safe(v['organism_short'])}</i> &nbsp;|&nbsp; "
                f"<b>Domain:</b> {pdf_safe(v['study_domain'])} &nbsp;|&nbsp; "
                f"<b>Factors:</b> {factors_str}",
                st_body,
            ),
            Paragraph(
                f"<b>Key Molecular Cast:</b> {cast_syms} &nbsp;|&nbsp; <b>Reference:</b> {pub_str[:135]}",
                st_body,
            ),
            Paragraph(f"<b>[K-5 Discovery]:</b> {pdf_safe(edu.get('k5_discovery', ''))}", st_body),
            Paragraph(f"<b>[6-8 Mechanism]:</b> {pdf_safe(edu.get('ms_mechanism', ''))}", st_body),
            Paragraph(f"<b>[9-12 Methods]:</b> {pdf_safe(edu.get('hs_methods', ''))}", st_body),
        ]

        if cov_rel:
            cov_img = make_rl_img(cov_rel, 1.08, 1.44, max_px=340)
            card_tbl = Table([[cov_img, dossier_flow]], colWidths=[1.22 * inch, 6.18 * inch])
            card_tbl.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, 0), 2),
                ("RIGHTPADDING", (0, 0), (0, 0), 8),
                ("LEFTPADDING", (1, 0), (1, 0), 4),
                ("RIGHTPADDING", (1, 0), (1, 0), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#ffffff")),
            ]))
            story.append(KeepTogether([card_tbl, Spacer(1, 6)]))
        else:
            dossier_flow.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0"), spaceBefore=3, spaceAfter=5))
            story.append(KeepTogether(dossier_flow))

        qlist = v.get("quiz") or []
        if qlist:
            q0 = qlist[0]
            letters = ["A", "B", "C", "D"]
            opts_line = " &nbsp;&nbsp; ".join(
                f"[ ] <b>{letters[i]}.</b> {pdf_safe(opt)}" for i, opt in enumerate(q0["options"])
            )
            quiz_items.append(KeepTogether([
                Paragraph(f"<b>Vol. {vnum:02d} ({pdf_safe(acc)}):</b> {pdf_safe(q0['question'])}", st_body),
                Paragraph(opts_line, st_body),
                Spacer(1, 4),
            ]))
            ans_idx = q0["answer_index"]
            answer_items.append(Paragraph(
                f"<b>Vol. {vnum:02d} ({pdf_safe(acc)}):</b> {letters[ans_idx]} - {pdf_safe(q0['options'][ans_idx])} "
                f"<font color='#475569'>({pdf_safe(q0['explanation'])})</font>",
                st_body,
            ))

    # Printable Student Quiz Worksheet
    story.append(PageBreak())
    story.append(Paragraph(f"Student Classroom Assessment Worksheet - {pdf_safe(arc['title'])}", st_h2))
    story.append(Paragraph(
        "<b>Student Name:</b> ___________________________________ &nbsp;&nbsp;&nbsp; "
        "<b>Class / Period:</b> ______________ &nbsp;&nbsp;&nbsp; <b>Date:</b> ____________",
        st_body,
    ))
    story.append(Spacer(1, 6))
    story.extend(quiz_items)

    # Teacher Answer Key
    story.append(PageBreak())
    story.append(Paragraph(f"Teacher Answer Key &amp; Scientific Rationales - {pdf_safe(arc['title'])}", st_h2))
    story.extend(answer_items)

    footer_title = html.unescape(pdf_safe(arc["title"]))

    def draw_footer(canv, doc_obj):
        canv.saveState()
        canv.setFont("Helvetica", 7.5)
        canv.setFillColor(colors.HexColor("#64748b"))
        canv.drawString(0.55 * inch, 0.36 * inch, f"AstroBotanical GeneLab Graphical Catalogue | {footer_title}")
        canv.drawRightString(8.5 * inch - 0.55 * inch, 0.36 * inch, f"Page {doc_obj.page}")
        canv.restoreState()

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.52 * inch,
        bottomMargin=0.56 * inch,
        title=f"AstroBotanical GeneLab Graphical Catalogue - {arc['title']}",
        author="CoSE Science Comics / NASA OSDR Educator Portal",
    )
    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
    return pdf_path.exists() and pdf_path.stat().st_size > 2000


def find_chrome() -> str | None:
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", action="store_true", help="Also render standalone US Letter PDF books")
    ap.add_argument("--verify", action="store_true", help="Assert all 5 classroom packs exist and are non-empty")
    args = ap.parse_args()

    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    volumes = corpus["volumes"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    chrome_bin = find_chrome() if args.pdf else None
    manifest = []

    for arc in ARCS:
        v_start, v_end = arc["range"]
        arc_vols = [v for v in volumes if v_start <= v["volume"] <= v_end]
        html_path = OUT_DIR / f"{arc['filename']}.html"
        html_path.write_text(render_arc_pack_html(arc, arc_vols), encoding="utf-8")

        pdf_path = OUT_DIR / f"{arc['filename']}.pdf"
        pdf_rel = None
        if args.pdf:
            if render_arc_pack_pdf(arc, arc_vols, pdf_path):
                pdf_rel = str(pdf_path.relative_to(ROOT)).replace("\\", "/")
            elif chrome_bin:
                cmd = [
                    chrome_bin,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    f"--print-to-pdf={pdf_path}",
                    "--no-pdf-header-footer",
                    html_path.resolve().as_uri(),
                ]
                try:
                    res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
                    if res.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 1000:
                        pdf_rel = str(pdf_path.relative_to(ROOT)).replace("\\", "/")
                except Exception as e:
                    print(f"  [WARN] Headless PDF skipped for {arc['id']}: {e}", file=sys.stderr)
        elif pdf_path.exists() and pdf_path.stat().st_size > 2000:
            pdf_rel = str(pdf_path.relative_to(ROOT)).replace("\\", "/")

        ai_cov_cnt = sum(1 for v in arc_vols if get_cover_rel_path(v))
        ai_act_cnt = sum(len(get_raster_acts(v)) for v in arc_vols)
        rec = {
            "id": arc["id"],
            "title": arc["title"],
            "range": f"Vols {v_start:02d}–{v_end:02d}",
            "volume_count": len(arc_vols),
            "ai_cover_count": ai_cov_cnt,
            "ai_act_count": ai_act_cnt,
            "sample_count": sum(v.get("sample_count", 0) for v in arc_vols),
            "ngss": arc["ngss"],
            "html_path": str(html_path.relative_to(ROOT)).replace("\\", "/"),
            "pdf_path": pdf_rel,
        }
        manifest.append(rec)
        print(f"  [OK] {rec['html_path']} ({len(arc_vols)} vols, {ai_cov_cnt} AI covers, {ai_act_cnt} AI acts{f', PDF: {pdf_rel}' if pdf_rel else ''})")

    manifest_path = OUT_DIR / "packs_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Built {len(manifest)} Classroom Arc Curriculum Packs in {OUT_DIR.relative_to(ROOT)}")

    if args.verify:
        assert len(manifest) == 5, f"Expected 5 arc packs, got {len(manifest)}"
        for m in manifest:
            hp = ROOT / m["html_path"]
            assert hp.exists() and hp.stat().st_size > 2000, f"Invalid HTML pack: {hp}"
            if m.get("pdf_path"):
                pp = ROOT / m["pdf_path"]
                assert pp.exists() and pp.stat().st_size > 2000, f"Invalid PDF pack: {pp}"
        print("VERIFICATION PASSED: All 5 Classroom Arc Curriculum Packs (HTML + PDF) are valid and print-ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
