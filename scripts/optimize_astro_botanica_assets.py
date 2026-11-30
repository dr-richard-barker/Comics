#!/usr/bin/env python3
"""
Asset Optimizer & Manifest Generator for ASTRO-BOTANICA Manga Covers & Interior Pages.

Converts raw generated images into web-optimized WebP assets:
  1. Covers (900x1200): assets/astro_botanica/covers/vol-{XX}.webp
     tracked in data/astro_botanica_covers_manifest.json
  2. Interior Spreads (1400x788): assets/astro_botanica/pages/vol-{XX}/page-{LABEL}.webp
     tracked in data/astro_botanica_pages_manifest.json

Usage:
  python3 scripts/optimize_astro_botanica_assets.py --ingest <covers_map.json>
  python3 scripts/optimize_astro_botanica_assets.py --ingest-pages <pages_map.json>
  python3 scripts/optimize_astro_botanica_assets.py --verify
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
COVERS_DIR = ROOT / "assets" / "astro_botanica" / "covers"
PAGES_DIR = ROOT / "assets" / "astro_botanica" / "pages"
MANIFEST_PATH = ROOT / "data" / "astro_botanica_covers_manifest.json"
PAGES_MANIFEST_PATH = ROOT / "data" / "astro_botanica_pages_manifest.json"

COVER_TARGET = (900, 1200)
PAGE_TARGET = (1400, 788)
WEBP_QUALITY = 84
PAGE_WEBP_QUALITY = 82


def convert_image(src: Path, dst: Path, target_size: tuple[int, int], quality: int) -> dict:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        fitted = ImageOps.fit(im, target_size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        fitted.save(dst, format="WEBP", quality=quality, method=6)
        size_bytes = dst.stat().st_size
        return {
            "path": str(dst.relative_to(ROOT)).replace("\\", "/"),
            "width": fitted.width,
            "height": fitted.height,
            "bytes": size_bytes,
            "kb": round(size_bytes / 1024, 1),
            "has_raster": True,
        }


def normalize_page_slug(page_label: str) -> str:
    clean = re.sub(r"[^0-9A-Za-z]+", "-", str(page_label).strip()).strip("-")
    if clean.isdigit():
        return f"page-{int(clean):02d}"
    return f"page-{clean.lower()}"


def ingest_covers_from_map(mapping: dict[str, str]) -> None:
    manifest = {}
    if MANIFEST_PATH.exists():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    converted = 0
    for vol_num_raw, raw_path_str in mapping.items():
        vol_num = int(vol_num_raw)
        src = Path(raw_path_str)
        if not src.exists():
            raise FileNotFoundError(f"Source image not found for Vol {vol_num}: {src}")
        dst = COVERS_DIR / f"vol-{vol_num:02d}.webp"
        info = convert_image(src, dst, COVER_TARGET, WEBP_QUALITY)
        manifest[str(vol_num)] = info
        converted += 1
        print(f"  [OK] Cover Vol {vol_num:02d} -> {dst.relative_to(ROOT)} ({info['width']}x{info['height']}, {info['kb']} KB)")

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Successfully converted {converted} cover plates and updated {MANIFEST_PATH.relative_to(ROOT)}")


def ingest_pages_from_map(mapping: dict[str, dict[str, str]]) -> None:
    """
    mapping format:
      {
        "1": { "1": "/abs/path/to/vol01_p01.png", "30": "/abs/path/to/vol01_p30.png" },
        "45": { "1": "/abs/path/to/vol45_p01.png" }
      }
    """
    manifest = {}
    if PAGES_MANIFEST_PATH.exists():
        try:
            manifest = json.loads(PAGES_MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    converted = 0
    for vol_num_raw, page_map in mapping.items():
        vol_num = int(vol_num_raw)
        vol_key = str(vol_num)
        manifest.setdefault(vol_key, {})
        for page_label_raw, raw_path_str in page_map.items():
            page_key = str(page_label_raw).strip()
            src = Path(raw_path_str)
            if not src.exists():
                raise FileNotFoundError(f"Source image not found for Vol {vol_num} Page {page_key}: {src}")
            slug = normalize_page_slug(page_key)
            dst = PAGES_DIR / f"vol-{vol_num:02d}" / f"{slug}.webp"
            info = convert_image(src, dst, PAGE_TARGET, PAGE_WEBP_QUALITY)
            manifest[vol_key][page_key] = info
            converted += 1
            print(f"  [OK] Vol {vol_num:02d} Page {page_key} -> {dst.relative_to(ROOT)} ({info['width']}x{info['height']}, {info['kb']} KB)")

    PAGES_MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    PAGES_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Successfully converted {converted} interior page plates and updated {PAGES_MANIFEST_PATH.relative_to(ROOT)}")


def verify() -> int:
    if not MANIFEST_PATH.exists():
        print(f"Manifest missing: {MANIFEST_PATH.relative_to(ROOT)}", file=sys.stderr)
        return 1
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    errors = []
    for vol_str, info in manifest.items():
        p = ROOT / info["path"]
        if not p.exists():
            errors.append(f"Missing cover file for Vol {vol_str}: {p}")
        elif p.stat().st_size == 0:
            errors.append(f"Empty cover file for Vol {vol_str}: {p}")

    page_count = 0
    if PAGES_MANIFEST_PATH.exists():
        p_manifest = json.loads(PAGES_MANIFEST_PATH.read_text(encoding="utf-8"))
        for vol_str, pages_dict in p_manifest.items():
            for page_key, info in pages_dict.items():
                p = ROOT / info["path"]
                page_count += 1
                if not p.exists():
                    errors.append(f"Missing page plate for Vol {vol_str} Page {page_key}: {p}")
                elif p.stat().st_size == 0:
                    errors.append(f"Empty page plate for Vol {vol_str} Page {page_key}: {p}")

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(f"VERIFICATION PASSED: All {len(manifest)} manifest covers and {page_count} interior page plates exist and are valid.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ingest", help="Path to JSON file mapping vol_num -> cover_source_image_path")
    parser.add_argument("--ingest-pages", help="Path to JSON file mapping vol_num -> { page_label: page_source_image_path }")
    parser.add_argument("--verify", action="store_true", help="Verify all manifest covers and interior page plates exist")
    args = parser.parse_args()

    if args.ingest:
        mapping_data = json.loads(Path(args.ingest).read_text(encoding="utf-8"))
        ingest_covers_from_map(mapping_data)
        return 0
    elif args.ingest_pages:
        mapping_data = json.loads(Path(args.ingest_pages).read_text(encoding="utf-8"))
        ingest_pages_from_map(mapping_data)
        return 0
    elif args.verify:
        return verify()
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
