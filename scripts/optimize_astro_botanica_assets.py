#!/usr/bin/env python3
"""
Asset Optimizer & Manifest Generator for ASTRO-BOTANICA & CoSE Cast Assets.

Converts raw generated images into web-optimized WebP assets across 4 tiers:
  1. Covers (900x1200): assets/astro_botanica/covers/vol-{XX}.webp
     tracked in data/astro_botanica_covers_manifest.json
  2. Cast Portraits (600x600): assets/cast/{ID}.webp
     tracked in data/cast_portraits_manifest.json
  3. Act Key-Art Plates (1400x788): assets/astro_botanica/acts/vol-{XX}/act-{1|2|3}.webp
     tracked in data/astro_botanica_acts_manifest.json
  4. Interior Spreads (1400x788): assets/astro_botanica/pages/vol-{XX}/page-{LABEL}.webp
     tracked in data/astro_botanica_pages_manifest.json

Usage:
  python3 scripts/optimize_astro_botanica_assets.py --ingest <covers_map.json>
  python3 scripts/optimize_astro_botanica_assets.py --ingest-cast <cast_map.json>
  python3 scripts/optimize_astro_botanica_assets.py --ingest-acts <acts_map.json>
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
ACTS_DIR = ROOT / "assets" / "astro_botanica" / "acts"
CAST_DIR = ROOT / "assets" / "cast"

MANIFEST_PATH = ROOT / "data" / "astro_botanica_covers_manifest.json"
PAGES_MANIFEST_PATH = ROOT / "data" / "astro_botanica_pages_manifest.json"
ACTS_MANIFEST_PATH = ROOT / "data" / "astro_botanica_acts_manifest.json"
CAST_MANIFEST_PATH = ROOT / "data" / "cast_portraits_manifest.json"

COVER_TARGET = (900, 1200)
CAST_TARGET = (600, 600)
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


def load_json_safe(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def ingest_covers_from_map(mapping: dict[str, str]) -> None:
    manifest = load_json_safe(MANIFEST_PATH)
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


def ingest_cast_from_map(mapping: dict[str, str]) -> None:
    manifest = load_json_safe(CAST_MANIFEST_PATH)
    converted = 0
    for cast_id_raw, raw_path_str in mapping.items():
        cast_id = re.sub(r"[^0-9A-Za-z_-]+", "-", str(cast_id_raw).strip()).strip("-").lower()
        src = Path(raw_path_str)
        if not src.exists():
            raise FileNotFoundError(f"Source image not found for Cast '{cast_id}': {src}")
        dst = CAST_DIR / f"{cast_id}.webp"
        info = convert_image(src, dst, CAST_TARGET, WEBP_QUALITY)
        manifest[cast_id] = info
        converted += 1
        print(f"  [OK] Cast '{cast_id}' -> {dst.relative_to(ROOT)} ({info['width']}x{info['height']}, {info['kb']} KB)")

    CAST_MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    CAST_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Successfully converted {converted} cast portraits and updated {CAST_MANIFEST_PATH.relative_to(ROOT)}")


def ingest_acts_from_map(mapping: dict[str, dict[str, str]]) -> None:
    """
    mapping format:
      { "1": { "1": "/abs/path/vol01_act1.jpg", "2": "/abs/path/vol01_act2.jpg" } }
    """
    manifest = load_json_safe(ACTS_MANIFEST_PATH)
    converted = 0
    for vol_num_raw, act_map in mapping.items():
        vol_num = int(vol_num_raw)
        vol_key = str(vol_num)
        manifest.setdefault(vol_key, {})
        for act_num_raw, raw_path_str in act_map.items():
            act_num = int(act_num_raw)
            if act_num not in (1, 2, 3):
                raise ValueError(f"Act number must be 1, 2, or 3 (got {act_num})")
            src = Path(raw_path_str)
            if not src.exists():
                raise FileNotFoundError(f"Source image not found for Vol {vol_num} Act {act_num}: {src}")
            dst = ACTS_DIR / f"vol-{vol_num:02d}" / f"act-{act_num}.webp"
            info = convert_image(src, dst, PAGE_TARGET, PAGE_WEBP_QUALITY)
            manifest[vol_key][str(act_num)] = info
            converted += 1
            print(f"  [OK] Vol {vol_num:02d} Act {act_num} -> {dst.relative_to(ROOT)} ({info['width']}x{info['height']}, {info['kb']} KB)")

    ACTS_MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    ACTS_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Successfully converted {converted} act plates and updated {ACTS_MANIFEST_PATH.relative_to(ROOT)}")


def ingest_pages_from_map(mapping: dict[str, dict[str, str]]) -> None:
    manifest = load_json_safe(PAGES_MANIFEST_PATH)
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
    manifest = load_json_safe(MANIFEST_PATH)
    errors = []
    for vol_str, info in manifest.items():
        p = ROOT / info["path"]
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"Missing or empty cover file for Vol {vol_str}: {p}")

    cast_manifest = load_json_safe(CAST_MANIFEST_PATH)
    for cast_id, info in cast_manifest.items():
        p = ROOT / info["path"]
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"Missing or empty cast portrait for '{cast_id}': {p}")

    act_count = 0
    acts_manifest = load_json_safe(ACTS_MANIFEST_PATH)
    for vol_str, acts_dict in acts_manifest.items():
        for act_key, info in acts_dict.items():
            p = ROOT / info["path"]
            act_count += 1
            if not p.exists() or p.stat().st_size == 0:
                errors.append(f"Missing or empty act plate for Vol {vol_str} Act {act_key}: {p}")

    page_count = 0
    p_manifest = load_json_safe(PAGES_MANIFEST_PATH)
    for vol_str, pages_dict in p_manifest.items():
        for page_key, info in pages_dict.items():
            p = ROOT / info["path"]
            page_count += 1
            if not p.exists() or p.stat().st_size == 0:
                errors.append(f"Missing or empty page plate for Vol {vol_str} Page {page_key}: {p}")

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(
        f"VERIFICATION PASSED: All {len(manifest)} covers, {len(cast_manifest)} cast portraits, "
        f"{act_count} act plates, and {page_count} interior page plates exist and are valid."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ingest", help="Path to JSON file mapping vol_num -> cover_source_image_path")
    parser.add_argument("--ingest-cast", help="Path to JSON file mapping cast_id -> cast_source_image_path")
    parser.add_argument("--ingest-acts", help="Path to JSON file mapping vol_num -> { act_num: act_source_image_path }")
    parser.add_argument("--ingest-pages", help="Path to JSON file mapping vol_num -> { page_label: page_source_image_path }")
    parser.add_argument("--verify", action="store_true", help="Verify all manifest assets exist")
    args = parser.parse_args()

    if args.ingest:
        ingest_covers_from_map(json.loads(Path(args.ingest).read_text(encoding="utf-8")))
        return 0
    if args.ingest_cast:
        ingest_cast_from_map(json.loads(Path(args.ingest_cast).read_text(encoding="utf-8")))
        return 0
    if args.ingest_acts:
        ingest_acts_from_map(json.loads(Path(args.ingest_acts).read_text(encoding="utf-8")))
        return 0
    if args.ingest_pages:
        ingest_pages_from_map(json.loads(Path(args.ingest_pages).read_text(encoding="utf-8")))
        return 0
    if args.verify:
        return verify()

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
