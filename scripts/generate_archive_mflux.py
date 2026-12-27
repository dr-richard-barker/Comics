#!/usr/bin/env python3
"""
Local Apple Silicon MLX (`mflux` FLUX.2-klein-4B) Batch Art Generator & Verifier
for the 114-Issue CoSE Research Archive (`data/comics_catalog.json`).

Generates:
  - Issue Cover: assets/archive/issue-{NNN}/cover.webp (880x600 WebP, 2x Retina of 440x300)
  - 5 Story Panels: assets/archive/issue-{NNN}/panel-{1..5}.webp (1024x576 WebP)

Tracked in `data/archive_art_manifest.json`.
Note: `HF_HUB_DISABLE_XET=1` is set before importing `mflux`/`huggingface_hub`
to avoid HuggingFace Xet CAS endpoint timeouts and use standard HTTPS downloads.
"""
from __future__ import annotations

import os

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CATALOG_PATH = DATA_DIR / "comics_catalog.json"
MANIFEST_PATH = DATA_DIR / "archive_art_manifest.json"
ASSETS_ARCHIVE_DIR = ROOT / "assets" / "archive"

PILOT_ISSUES = [1, 30, 55]

COVER_SIZE = (880, 600)
COVER_GEN_SIZE = (896, 608)
PANEL_SIZE = (1024, 576)

SERIES_STYLE_PROMPTS = {
    "blueprint-manga": (
        "Japanese seinen sci-fi anime key art illustration, crisp black sumi-ink linework, "
        "deep Prussian-blue orbital shadow with luminous cyan laminar wind-streamline ribbons and rich cel-shaded highlights"
    ),
    "cyber-genomics": (
        "Seinen cyberpunk bioluminescent anime key art illustration, crisp black ink linework, "
        "deep violet-indigo orbital lab shadows with glowing neon-teal and magenta double-helix chromatin light streams"
    ),
    "cosmic-kirby": (
        "Bold retro cosmic space illustration with heavy dramatic black sumi-ink spotting, "
        "crackling golden-amber starfield energy arcs, radiant stippled light halos, and vibrant cel-shaded colors"
    ),
    "botanical-ghibli": (
        "Lush Studio Ghibli-inspired botanical watercolor sci-fi anime illustration, warm hand-inked contours, "
        "luminous emerald-jade leaves, glowing chloroplasts, and golden sunlight motes in zero gravity"
    ),
    "solarpunk-woodcut": (
        "Solarpunk hand-carved terracotta woodcut-linocut sci-fi illustration, bold carved ink contours, "
        "rich burnt-sienna, golden-ochre, and vibrant sprout-green palette under a starry lunar Earthrise"
    ),
    "bio-action": (
        "Dynamic bio-action cellular sci-fi anime illustration, kinetic ink speed-lines, "
        "vivid crimson, emerald, and electric-cyan cellular energy lighting"
    ),
    "maker-risograph": (
        "Vibrant teal, coral-pink, and golden-yellow risograph print sci-fi illustration "
        "with tactile fine print grain and crisp black ink contours"
    ),
    "pixel-isometric": (
        "Detailed 16-bit isometric pixel-art space habitat scene, retro-futurist space colony simulation game aesthetic, "
        "crisp pixel clusters, glowing indigo and cyan lighting"
    ),
}

CAST_VISUAL_DESCRIPTIONS = {
    "doc-b": "a friendly tousled-haired space biologist in a white lab coat over a teal flight vest wearing glowing cyan AR glasses",
    "sprout": "a heroic expressive green Arabidopsis seedling floating inside a translucent zero-gravity water bubble with glowing roots",
    "myco": "a charming glowing orange-capped mushroom mycelium bio-architect weaving golden fungal threads",
    "statolith": "a luminous faceted purple-and-gold crystalline gravity-compass plastid character",
    "pixel": "a sleek cute hovering cyan-screened holographic AI companion robot droid",
    "astra": "a confident braided female astronaut physiologist in a white-and-crimson space flight suit",
}

MOTIF_DESCRIPTIONS = {
    "cfd-leaf-plume": "a glowing emerald Arabidopsis leaf inside an orbital wind-tunnel showing laminar airflow streamlines and boundary-layer mist",
    "fvcb-carbon-cycle": "radiant photosynthesis chloroplasts exchanging cyan CO2 and golden O2 streams inside an orbital plant chamber",
    "hardware-chambers-cfd": "modular orbital plant growth chambers bathed in precision magenta and cyan LED telemetry beams",
    "solar-radiation-shield": "a spacefaring plant habitat shielded from crackling cosmic radiation arcs by glowing emerald-gold repair beams",
    "cosmic-ray-shield": "glowing sapphire-and-gold magnetospheric energy arcs deflecting cosmic rays around luminous emerald spaceflight seedlings",
    "closed-loop-dome": "a sunlit geodesic lunar regolith greenhouse dome built with sintered terracotta regolith bricks and golden mycelium webs",
    "regolith-sinter-brick": "interlocking lunar basalt bricks fused by luminous golden fungal hyphae supporting sprouting green crops",
    "circadian-clock-ring": "a luminous concentric ring of bioluminescent violet, teal, and golden light pulses orbiting a glowing plant leaf inside a dark space station lab",
    "seed-digital-twin": "a delicate translucent glowing emerald Arabidopsis seed suspended beside its shimmering golden holographic wireframe projection in zero gravity",
    "astronaut-muscle-vitals": "crimson-and-cyan glowing cellular energy ribbons linking a weightless astronaut suit with thriving vibrant green space-grown crops",
    "aruco-color-card": "vibrant green plant roots branching gracefully through a clear illuminated hydroponic tray under colorful coral, teal, and golden optical studio lamps",
    "isometric-lunar-city": "a bustling glowing isometric lunar academy colony of domed glass greenhouses, solar arrays, and tiny hydroponic modules nestled in blue-indigo crater terrain",
}

ZERO_TEXT_SUFFIX = (
    "Wordless pure visual scene filling 100% of the canvas from edge to edge with clean atmospheric sky and background."
)


def clean_text_for_prompt(text: str, max_len: int = 180) -> str:
    """Strip URLs, math operators, and excessive punctuation so diffusion models don't hallucinate text."""
    s = re.sub(r"https?://\S+", "", str(text or ""))
    s = re.sub(r"[=<>±×÷∑√µλδβνρα_^{}\[\]|`~]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .,:;-")
    if len(s) > max_len:
        s = s[:max_len].rsplit(" ", 1)[0]
    return s


def describe_cast(char_ids: list[str], limit: int = 2) -> str:
    chosen = [CAST_VISUAL_DESCRIPTIONS[cid] for cid in (char_ids or []) if cid in CAST_VISUAL_DESCRIPTIONS][:limit]
    if not chosen:
        chosen = [CAST_VISUAL_DESCRIPTIONS["doc-b"], CAST_VISUAL_DESCRIPTIONS["sprout"]]
    return " alongside ".join(chosen)


def build_cover_prompt(comic: dict[str, Any]) -> str:
    style = SERIES_STYLE_PROMPTS.get(comic.get("art_style", ""), SERIES_STYLE_PROMPTS["blueprint-manga"])
    cast_desc = describe_cast(comic.get("characters", []), limit=2)
    motif = MOTIF_DESCRIPTIONS.get(
        comic.get("scene_motif", ""),
        "glowing botanical spaceflight chambers and bioluminescent emerald seedlings",
    )
    return (
        f"Cinematic wide-angle key art illustration. {style}. "
        f"Featuring {cast_desc} framed around {motif} inside an orbital space station cupola overlooking sapphire Earth and starry deep space. "
        f"{ZERO_TEXT_SUFFIX}"
    )


def build_panel_prompt(comic: dict[str, Any], panel: dict[str, Any]) -> str:
    style = SERIES_STYLE_PROMPTS.get(comic.get("art_style", ""), SERIES_STYLE_PROMPTS["blueprint-manga"])
    pnum = int(panel.get("number", 1))
    speaker = panel.get("speaker", "doc-b")
    buddy = next((c for c in comic.get("characters", []) if c != speaker), "pixel")
    speaker_desc = CAST_VISUAL_DESCRIPTIONS.get(speaker, CAST_VISUAL_DESCRIPTIONS["doc-b"])
    buddy_desc = CAST_VISUAL_DESCRIPTIONS.get(buddy, CAST_VISUAL_DESCRIPTIONS["pixel"])
    motif = MOTIF_DESCRIPTIONS.get(
        comic.get("scene_motif", ""),
        "glowing spaceflight plant chambers and emerald leaves in zero gravity",
    )

    if pnum == 1:
        beat = f"Wide establishing cinematic shot of {speaker_desc} beside {buddy_desc} observing {motif} in weightless orbit above glowing blue Earth"
    elif pnum == 2:
        beat = f"Dramatic close-up visual scene of {speaker_desc} watching glowing cosmic energy waves and zero-gravity mist swirling around {motif}"
    elif pnum == 3:
        beat = f"Focused laboratory action scene of {speaker_desc} and {buddy_desc} operating luminous optical sensors and glass growth chambers around {motif}"
    elif pnum == 4:
        beat = f"Luminous dual-scale cellular and orbital cutaway revealing glowing emerald chloroplasts, golden double-helix DNA strands, and radiant light beams inside {motif}"
    else:
        beat = f"Inspiring panoramic horizon inside a lush sunlit lunar and orbital botanical greenhouse dome overlooking starry space and blue Earthrise with {speaker_desc} and {buddy_desc}"

    return f"Widescreen 16:9 cinematic illustration. {style}. {beat}. {ZERO_TEXT_SUFFIX}"


def load_catalog() -> dict[str, Any]:
    if not CATALOG_PATH.exists():
        raise FileNotFoundError(f"Missing {CATALOG_PATH}. Run python3 scripts/build_comics_data.py first.")
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def load_manifest() -> dict[str, Any]:
    if MANIFEST_PATH.exists():
        try:
            return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_manifest(manifest: dict[str, Any]) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def print_status(catalog: dict[str, Any], manifest: dict[str, Any]) -> None:
    comics = catalog.get("comics", [])
    total_issues = len(comics)
    covers_done = 0
    panels_done = 0
    series_stats: dict[str, dict[str, int]] = {}

    for c in comics:
        sid = c["series_id"]
        st = series_stats.setdefault(sid, {"total": 0, "covers": 0, "panels": 0})
        st["total"] += 1
        entry = manifest.get(str(c["issue_number"]), {})
        cov = entry.get("cover", {})
        if cov and (ROOT / cov.get("path", "")).exists():
            covers_done += 1
            st["covers"] += 1
        for p_idx in range(1, 6):
            pi = (entry.get("panels") or {}).get(str(p_idx), {})
            if pi and (ROOT / pi.get("path", "")).exists():
                panels_done += 1
                st["panels"] += 1

    print("=== RESEARCH ARCHIVE LOCAL MLX ART QUEUE STATUS ===")
    print(f"  Covers : {covers_done:3d} / {total_issues} ({total_issues - covers_done} remaining)")
    print(f"  Panels : {panels_done:3d} / {total_issues * 5} ({total_issues * 5 - panels_done} remaining)")
    for s in catalog.get("series", []):
        st = series_stats.get(s["id"], {"total": 0, "covers": 0, "panels": 0})
        print(
            f"  - S{s['number']} ({s['art_style']:17s}): "
            f"{st['covers']:2d}/{st['total']:2d} covers | {st['panels']:3d}/{st['total']*5:3d} panels"
        )


def verify_manifest(manifest: dict[str, Any]) -> int:
    covers_ok = 0
    panels_ok = 0
    errors: list[str] = []

    for issue_key, entry in sorted(manifest.items(), key=lambda kv: int(kv[0])):
        cov = entry.get("cover")
        if cov:
            p = ROOT / cov["path"]
            if not p.exists():
                errors.append(f"Missing cover file: {cov['path']}")
            else:
                with Image.open(p) as im:
                    if im.size != COVER_SIZE:
                        errors.append(f"Cover {cov['path']} size {im.size} != {COVER_SIZE}")
                    else:
                        covers_ok += 1
        for pnum, pi in sorted((entry.get("panels") or {}).items(), key=lambda kv: int(kv[0])):
            p = ROOT / pi["path"]
            if not p.exists():
                errors.append(f"Missing panel file: {pi['path']}")
            else:
                with Image.open(p) as im:
                    if im.size != PANEL_SIZE:
                        errors.append(f"Panel {pi['path']} size {im.size} != {PANEL_SIZE}")
                    else:
                        panels_ok += 1

    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1

    print(f"VERIFICATION PASSED: {covers_ok} Research Archive covers ({COVER_SIZE[0]}x{COVER_SIZE[1]}) and {panels_ok} panels ({PANEL_SIZE[0]}x{PANEL_SIZE[1]}) are valid.")
    return 0


def load_flux2_model(quantize: int, full_text_encoder: bool):
    from mflux.models.common.config.model_config import ModelConfig
    from mflux.models.flux2.variants import Flux2Klein

    t0 = time.time()
    try:
        model = Flux2Klein(
            model_config=ModelConfig.flux2_klein_4b(),
            quantize=quantize,
            small_text_encoder=not full_text_encoder,
        )
    except Exception as exc:
        if not full_text_encoder:
            print(f"[WARN] small_text_encoder init failed ({exc}); falling back to full text encoder...", flush=True)
            model = Flux2Klein(
                model_config=ModelConfig.flux2_klein_4b(),
                quantize=quantize,
                small_text_encoder=False,
            )
        else:
            raise
    print(f"Loaded Flux2Klein (quantize={quantize}) in {time.time() - t0:.1f}s.", flush=True)
    return model


def save_webp(pil_img: Image.Image, out_path: Path, target_size: tuple[int, int], quality: int) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = pil_img.convert("RGB")
    if img.size != target_size:
        img = img.resize(target_size, Image.Resampling.LANCZOS)
    img.save(out_path, format="WEBP", quality=quality, method=6)


def select_target_comics(args: argparse.Namespace, catalog: dict[str, Any], manifest: dict[str, Any]) -> list[dict[str, Any]]:
    comics = catalog.get("comics", [])
    if args.pilot:
        wanted = set(PILOT_ISSUES)
        return [c for c in comics if c["issue_number"] in wanted]
    if args.issues:
        wanted = {int(x.strip()) for x in args.issues.split(",") if x.strip()}
        return [c for c in comics if c["issue_number"] in wanted]
    if args.series is not None:
        return [c for c in comics if c["series_number"] == args.series]
    if args.next:
        selected = []
        for c in comics:
            entry = manifest.get(str(c["issue_number"]), {})
            cov_exists = bool(entry.get("cover") and (ROOT / entry["cover"].get("path", "")).exists())
            panels_exist = all(
                bool((entry.get("panels") or {}).get(str(p), {}).get("path") and (ROOT / entry["panels"][str(p)]["path"]).exists())
                for p in range(1, 6)
            )
            needs_cover = not args.panels_only and not cov_exists
            needs_panels = not args.covers_only and not panels_exist
            if args.overwrite or needs_cover or needs_panels:
                selected.append(c)
                if len(selected) >= args.next:
                    break
        return selected
    return []


def run_generation(args: argparse.Namespace, catalog: dict[str, Any], manifest: dict[str, Any]) -> int:
    targets = select_target_comics(args, catalog, manifest)
    if not targets:
        print("No target issues selected or all selected issues are already illustrated.")
        return 0

    print(f"Selected {len(targets)} issue(s): {[c['issue_number'] for c in targets]}", flush=True)
    model = load_flux2_model(quantize=args.quantize, full_text_encoder=args.full_text_encoder)

    total_generated = 0
    for comic in targets:
        num = int(comic["issue_number"])
        key = str(num)
        issue_dir = ASSETS_ARCHIVE_DIR / f"issue-{num:03d}"
        entry = manifest.setdefault(
            key,
            {
                "id": comic["id"],
                "series_number": comic["series_number"],
                "art_style": comic["art_style"],
                "model": f"mflux-flux2-klein-4b-q{args.quantize}",
                "panels": {},
            },
        )
        entry["id"] = comic["id"]
        entry["series_number"] = comic["series_number"]
        entry["art_style"] = comic["art_style"]
        entry["model"] = f"mflux-flux2-klein-4b-q{args.quantize}"
        entry.setdefault("panels", {})

        # 1. Cover
        if not args.panels_only:
            cov_rel = f"assets/archive/issue-{num:03d}/cover.webp"
            cov_abs = ROOT / cov_rel
            if args.overwrite or not cov_abs.exists():
                seed = num * 100 + args.seed_offset
                prompt = build_cover_prompt(comic)
                t0 = time.time()
                print(f"[Issue #{num:03d} · {comic['art_style']}] Generating cover...", flush=True)
                gen = model.generate_image(
                    seed=seed,
                    prompt=prompt,
                    width=COVER_GEN_SIZE[0],
                    height=COVER_GEN_SIZE[1],
                    guidance=1.0,
                    num_inference_steps=4,
                )
                save_webp(gen.image, cov_abs, COVER_SIZE, quality=86)
                kb = cov_abs.stat().st_size / 1024.0
                entry["cover"] = {
                    "path": cov_rel,
                    "width": COVER_SIZE[0],
                    "height": COVER_SIZE[1],
                    "seed": seed,
                    "size_kb": round(kb, 1),
                }
                save_manifest(manifest)
                total_generated += 1
                print(f"  [OK] {cov_rel} ({COVER_SIZE[0]}x{COVER_SIZE[1]}, {kb:.1f} KB, {time.time() - t0:.1f}s)", flush=True)

        # 2. Panels 1..5
        if not args.covers_only:
            for panel in comic.get("panels", []):
                pnum = int(panel["number"])
                pnl_rel = f"assets/archive/issue-{num:03d}/panel-{pnum}.webp"
                pnl_abs = ROOT / pnl_rel
                if args.overwrite or not pnl_abs.exists():
                    seed = num * 100 + pnum + args.seed_offset
                    prompt = build_panel_prompt(comic, panel)
                    t0 = time.time()
                    print(f"[Issue #{num:03d} · {comic['art_style']}] Generating panel {pnum}/5...", flush=True)
                    gen = model.generate_image(
                        seed=seed,
                        prompt=prompt,
                        width=PANEL_SIZE[0],
                        height=PANEL_SIZE[1],
                        guidance=1.0,
                        num_inference_steps=4,
                    )
                    save_webp(gen.image, pnl_abs, PANEL_SIZE, quality=85)
                    kb = pnl_abs.stat().st_size / 1024.0
                    entry["panels"][str(pnum)] = {
                        "path": pnl_rel,
                        "width": PANEL_SIZE[0],
                        "height": PANEL_SIZE[1],
                        "seed": seed,
                        "size_kb": round(kb, 1),
                    }
                    save_manifest(manifest)
                    total_generated += 1
                    print(f"  [OK] {pnl_rel} ({PANEL_SIZE[0]}x{PANEL_SIZE[1]}, {kb:.1f} KB, {time.time() - t0:.1f}s)", flush=True)

    print(f"Done. Generated {total_generated} WebP plates in {ASSETS_ARCHIVE_DIR}.")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local M5 Pro mflux generator & verifier for Research Archive comics.")
    parser.add_argument("--status", action="store_true", help="Print Research Archive illustration coverage.")
    parser.add_argument("--verify", action="store_true", help="Verify all files in data/archive_art_manifest.json.")
    parser.add_argument("--pilot", action="store_true", help="Generate the 3-issue pilot (#1, #30, #55 = 18 plates).")
    parser.add_argument("--issues", type=str, default=None, help="Comma-separated issue numbers (e.g. '1,30,55').")
    parser.add_argument("--series", type=int, default=None, help="Generate all issues in a series number (1..8).")
    parser.add_argument("--next", type=int, default=None, help="Generate the next N unillustrated issues.")
    parser.add_argument("--covers-only", action="store_true", help="Only generate issue covers.")
    parser.add_argument("--panels-only", action="store_true", help="Only generate the 5 story panels.")
    parser.add_argument("--quantize", type=int, default=8, choices=[4, 8], help="MLX quantization bits (default: 8).")
    parser.add_argument("--full-text-encoder", action="store_true", help="Use full 4B Qwen3 text encoder instead of small_text_encoder.")
    parser.add_argument("--seed-offset", type=int, default=0, help="Deterministic seed offset.")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate existing WebP files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    catalog = load_catalog()
    manifest = load_manifest()

    if args.status:
        print_status(catalog, manifest)
        return 0
    if args.verify:
        return verify_manifest(manifest)
    if args.pilot or args.issues or args.series is not None or args.next:
        return run_generation(args, catalog, manifest)

    print_status(catalog, manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
