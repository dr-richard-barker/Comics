#!/usr/bin/env python3
"""
Generate a 1200x630 Open Graph / Twitter Card social preview banner (assets/og-card.jpg)
composited from the portal's live AI-illustrated covers and 6 CoSE Cast Portraits.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "assets" / "og-card.jpg"

FONT_BOLD_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial Bold.ttf",
]
FONT_REG_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (FONT_BOLD_CANDIDATES if bold else FONT_REG_CANDIDATES):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def round_rect_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def paste_cover_card(canvas: Image.Image, img_path: Path, cx: int, cy: int, w: int, h: int, angle: float, border_color: tuple[int, int, int]) -> None:
    if not img_path.exists():
        return
    with Image.open(img_path) as im:
        im = im.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)

    pad = 4
    card = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle([0, 0, w + pad * 2 - 1, h + pad * 2 - 1], radius=12, fill=(*border_color, 255))
    mask = round_rect_mask(w, h, 9)
    card.paste(im, (pad, pad), mask)

    # Drop shadow
    shadow = Image.new("RGBA", (card.width + 28, card.height + 28), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([14, 14, card.width + 13, card.height + 13], radius=14, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    shadow.paste(card, (10, 8), card)

    rotated = shadow.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(rotated, (cx - rotated.width // 2, cy - rotated.height // 2))


def paste_cast_circle(canvas: Image.Image, img_path: Path, cx: int, cy: int, diameter: int, ring_color: tuple[int, int, int]) -> None:
    if not img_path.exists():
        return
    with Image.open(img_path) as im:
        im = im.convert("RGBA").resize((diameter, diameter), Image.Resampling.LANCZOS)
    mask = Image.new("L", (diameter, diameter), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, diameter - 1, diameter - 1], fill=255)

    ring_d = diameter + 6
    badge = Image.new("RGBA", (ring_d, ring_d), (0, 0, 0, 0))
    ImageDraw.Draw(badge).ellipse([0, 0, ring_d - 1, ring_d - 1], fill=(*ring_color, 255))
    badge.paste(im, (3, 3), mask)
    canvas.alpha_composite(badge, (cx - ring_d // 2, cy - ring_d // 2))


def main() -> int:
    W, H = 1200, 630
    canvas = Image.new("RGBA", (W, H), (5, 10, 24, 255))

    # Deep-space gradient backdrop
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gpx = grad.load()
    for y in range(H):
        t = y / float(H - 1)
        for x in range(W):
            u = x / float(W - 1)
            r = int(5 + 14 * u + 8 * t)
            g = int(10 + 20 * (1 - t) * u + 14 * t)
            b = int(26 + 38 * u + 22 * (1 - t))
            gpx[x, y] = (r, g, b, 255)
    canvas = Image.alpha_composite(canvas, grad)

    # Atmospheric nebula glows
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([580, -80, 1260, 560], fill=(16, 185, 129, 55))
    gd.ellipse([700, 160, 1280, 720], fill=(56, 189, 248, 50))
    gd.ellipse([-120, 260, 460, 740], fill=(245, 158, 11, 35))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    canvas = Image.alpha_composite(canvas, glow)

    # Crisp subtle starfield & orbital ring arcs
    draw = ImageDraw.Draw(canvas)
    rng = random.Random(42)
    for _ in range(110):
        sx = rng.randint(12, W - 12)
        sy = rng.randint(12, H - 12)
        sr = rng.choice([1, 1, 1, 2])
        al = rng.randint(70, 210)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(248, 250, 252, al))

    draw.arc([500, -140, 1340, 700], start=130, end=295, fill=(56, 189, 248, 70), width=2)
    draw.arc([560, -80, 1280, 640], start=125, end=280, fill=(52, 211, 153, 80), width=2)

    # Right-side fanned AI cover collage (5 flagship & tankobon covers)
    covers = [
        (ROOT / "assets/novels/vol-04-kirbys-quantum-shield/cover.webp", 758, 200, 170, 227, -10, (245, 158, 11)),
        (ROOT / "assets/astro_botanica/covers/vol-46.webp", 1078, 196, 170, 227, 9, (56, 189, 248)),
        (ROOT / "assets/astro_botanica/covers/vol-51.webp", 770, 444, 174, 232, -6, (16, 185, 129)),
        (ROOT / "assets/novels/vol-01-breathless-in-zero-g/cover.webp", 1064, 444, 174, 232, 6, (251, 191, 36)),
        (ROOT / "assets/astro_botanica/covers/vol-01.webp", 922, 316, 220, 293, 0, (52, 211, 153)),
    ]
    for path, cx, cy, cw, ch, ang, bcol in covers:
        paste_cover_card(canvas, path, cx, cy, cw, ch, ang, bcol)

    draw = ImageDraw.Draw(canvas)

    # Left typography & brand column
    f_eyebrow = load_font(17, bold=True)
    f_title = load_font(51, bold=True)
    f_sub = load_font(27, bold=True)
    f_desc = load_font(19, bold=False)
    f_stat_n = load_font(26, bold=True)
    f_stat_l = load_font(13, bold=True)
    f_footer = load_font(16, bold=True)

    # Eyebrow pill
    draw.rounded_rectangle([54, 48, 560, 84], radius=18, fill=(6, 78, 59, 220), outline=(52, 211, 153, 255), width=2)
    draw.text((74, 56), "OPEN SCIENCE GRAPHIC NOVELS · NASA OSDR", font=f_eyebrow, fill=(236, 253, 245, 255))

    # Main Title
    draw.text((54, 104), "CoSE Science Comics", font=f_title, fill=(248, 250, 252, 255))
    draw.text((54, 172), "The Space Biology Chronicles", font=f_sub, fill=(56, 189, 248, 255))
    draw.text((54, 216), "Interactive K-12 & Researcher Graphic Novels across", font=f_desc, fill=(203, 213, 225, 255))
    draw.text((54, 244), "the ISS, Moon & Mars — 100% Verified NASA OSDR Science.", font=f_desc, fill=(203, 213, 225, 255))

    # 3 Stat Cards
    stats = [
        ("10", "FLAGSHIP NOVELS", (245, 158, 11)),
        ("90", "OSDR MANGA VOLS", (16, 185, 129)),
        ("114", "ARCHIVE COMICS", (139, 92, 246)),
    ]
    for i, (num, lbl, col) in enumerate(stats):
        bx = 54 + i * 184
        by = 296
        draw.rounded_rectangle([bx, by, bx + 170, by + 84], radius=12, fill=(15, 23, 42, 225), outline=(*col, 230), width=2)
        draw.text((bx + 18, by + 12), num, font=f_stat_n, fill=(248, 250, 252, 255))
        draw.text((bx + 18, by + 50), lbl, font=f_stat_l, fill=(*col, 255))

    # 6 AI Cast Portraits strip
    cast_specs = [
        ("doc-b", (56, 189, 248)),
        ("sprout", (74, 222, 128)),
        ("myco", (245, 158, 11)),
        ("statolith", (168, 85, 247)),
        ("pixel", (34, 211, 238)),
        ("astra", (244, 63, 94)),
    ]
    for idx, (cid, rcol) in enumerate(cast_specs):
        paste_cast_circle(canvas, ROOT / "assets" / "cast" / f"{cid}.webp", 92 + idx * 82, 466, 66, rcol)

    # Bottom attribution ribbon
    draw.line([(54, 540), (602, 540)], fill=(148, 163, 184, 90), width=1)
    draw.text((54, 558), "Dr. Richard J. Barker  |  dr-richard-barker.github.io/Comics", font=f_footer, fill=(226, 232, 240, 255))

    # Crisp subtle border frame
    draw.rounded_rectangle([14, 14, W - 15, H - 15], radius=18, outline=(56, 189, 248, 95), width=2)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(OUT_PATH, format="JPEG", quality=90, optimize=True)
    print(f"Generated {OUT_PATH.relative_to(ROOT)} ({W}x{H}, {OUT_PATH.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
