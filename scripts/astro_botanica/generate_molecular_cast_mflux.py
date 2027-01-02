#!/usr/bin/env python3
"""
Local Apple Silicon MLX (`mflux` FLUX.2-klein-4B) Generator & Verifier
for the 17 curated "Molecular Cast & Study Characters" Collector Portraits
(`assets/astro_botanica/cast_archetypes/*.webp`, 600x600 WebP).

Style-matched to both:
  - CoSE Cast Portraits (`assets/cast/*.webp`, 600x600)
  - 90-Vol Act Key-Art Plates (`assets/astro_botanica/acts/vol-XX/act-Y.webp`)

Tracked in `data/molecular_cast_manifest.json`.
Note: `HF_HUB_DISABLE_XET=1` is set before importing `mflux`/`huggingface_hub`.
"""
from __future__ import annotations

import os

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

import argparse
import json
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "data" / "molecular_cast_manifest.json"
OUT_DIR = ROOT / "assets" / "astro_botanica" / "cast_archetypes"

PORTRAIT_SIZE = (600, 600)
GEN_SIZE = (640, 640)

HOUSE_STYLE = (
    "High-craft colorful seinen sci-fi anime meets modern Marvel graphic novel collector trading-card portrait, "
    "crisp black sumi-ink linework, luminous cel-shaded cosmic colors, dramatic glowing rim lighting, "
    "rich painterly depth, centered hero composition"
)

ZERO_TEXT_SUFFIX = (
    "Wordless pure visual scene filling 100% of the canvas from edge to edge with clean atmospheric background."
)

ROSTER = [
    (
        "crew_astronaut",
        "scientist_crew",
        "portrait of a determined spaceflight astronaut in a sleek white-and-cyan pressurized flight suit with glowing helmet rim reflection, holding a translucent cylindrical plant chamber with a bright green seedling inside an orbital space station cupola overlooking glowing sapphire Earth and deep starfield",
        1101,
    ),
    (
        "crew_botanist",
        "scientist_crew",
        "portrait of an expressive friendly space botanist in a crisp white lab coat over a teal flight vest wearing glowing cyan holographic AR glasses, examining a radiant emerald seedling floating in a zero-gravity water bubble inside a futuristic orbital greenhouse module",
        1102,
    ),
    (
        "crop_arabidopsis",
        "crop_cultivar",
        "heroic botanical portrait of a lush green Arabidopsis thaliana rosette seedling with luminous white roots floating inside a crystal-clear zero-gravity water sphere illuminated by soft cyan and emerald rim light inside an orbital cupola overlooking Earth",
        1201,
    ),
    (
        "crop_lettuce",
        "crop_cultivar",
        "heroic botanical portrait of a vibrant ruffled red romaine Lactuca sativa lettuce head glistening with floating microgravity water droplets under glowing magenta and soft blue horticultural LED arrays inside a sleek orbital station plant chamber",
        1202,
    ),
    (
        "crop_cereal",
        "crop_cultivar",
        "heroic botanical portrait of golden-green Brachypodium and dwarf wheat grain spikes rising gracefully from glowing golden-cyan branching roots inside a transparent spaceflight hydroponic chamber framed by starry orbital night",
        1203,
    ),
    (
        "crop_solanum",
        "crop_cultivar",
        "heroic botanical portrait of a thriving dwarf space tomato vine bursting with glossy crimson cherry tomatoes and bright emerald leaves floating gently inside a sunlit orbital botanical dome overlooking starry deep space",
        1204,
    ),
    (
        "crop_fern",
        "crop_cultivar",
        "heroic botanical portrait of a graceful coiled emerald fern fiddlehead unfurling glowing golden-cyan spore motes inside a mist-filled transparent spaceflight growth chamber illuminated by cosmic starlight",
        1205,
    ),
    (
        "photoreceptor",
        "photoreceptor",
        "portrait of a luminous cosmic photoreceptor guardian character with a faceted crystalline prism crown and radiant expressive glowing eyes, absorbing vibrant magenta, sapphire-blue, and golden-amber light beams spiraling through a dark orbital observatory",
        1301,
    ),
    (
        "guardian_repair",
        "guardian_repair",
        "portrait of an armored heroic violet-and-gold molecular guardian character with glowing eyes and translucent hexagonal energy shields deflecting crackling crimson cosmic-ray arcs while cradling a glowing golden-cyan DNA double helix",
        1302,
    ),
    (
        "omics_sentinel",
        "omics_sentinel",
        "portrait of a sleek glowing indigo-and-cyan holographic intelligence spirit figure woven from delicate luminous gene-network constellations, spiraling emerald-gold data ribbons, and translucent crystalline facets against deep orbital space",
        1303,
    ),
    (
        "auxin_navigator",
        "auxin_navigator",
        "portrait of a charming luminous faceted purple-and-gold gravity-compass crystal character with warm glowing amber eyes floating gently inside an emerald plant root cell surrounded by swirling golden auxin light streams and starlight sparkles",
        1304,
    ),
    (
        "epigenome_weaver",
        "epigenome_weaver",
        "portrait of a serene translucent cyan-and-violet molecular weaver spirit with glowing hands gracefully threading radiant golden and magenta spherical orbs along coiled chromatin ribbons and a shimmering DNA double helix in cosmic darkness",
        1305,
    ),
    (
        "hypoxia_channel",
        "hypoxia_channel",
        "portrait of a crystalline sapphire-blue membrane gatekeeper guardian arching symmetrically to channel swirling bright cyan oxygen bubbles and glowing teal fluid currents through a lush emerald cellular backdrop",
        1306,
    ),
    (
        "hormone_herald",
        "hormone_herald",
        "portrait of a radiant emerald-and-gold winged botanical messenger sprite soaring through a sunlit zero-gravity greenhouse carrying luminous golden signaling pollen motes and curling green leaf ribbons",
        1307,
    ),
    (
        "ros_alchemist",
        "ros_alchemist",
        "portrait of a bold golden-and-emerald antioxidant alchemist guardian wearing luminous crystalline goggles, sweeping fiery orange spark bursts into calm glowing emerald-cyan protective energy waves inside a glowing plant cell",
        1308,
    ),
    (
        "cellwall_architect",
        "cellwall_architect",
        "portrait of an intricate teal-and-amber biomechanical weaver guardian locking luminous diagonal crystalline cellulose beams and glowing microtubule lattice cables across a deep emerald plant cell chamber",
        1309,
    ),
    (
        "chaperone_shield",
        "chaperone_shield",
        "portrait of a sturdy glowing amber-orange thermal armor guardian cradling delicate luminous golden-cyan ribbon structures safely inside a shimmering heat-shield aura against warm cosmic ember light",
        1310,
    ),
]


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        try:
            return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_manifest(manifest: dict) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def print_status(manifest: dict) -> None:
    done = 0
    print("=== MOLECULAR CAST ARCHETYPE PORTRAITS STATUS ===")
    for key, arch, _, _ in ROSTER:
        entry = manifest.get(key, {})
        path = ROOT / entry.get("path", f"assets/astro_botanica/cast_archetypes/{key}.webp")
        exists = path.exists()
        if exists:
            done += 1
        mark = "OK" if exists else "MISSING"
        print(f"  [{mark:7s}] {key:20s} ({arch})")
    print(f"Total: {done} / {len(ROSTER)} ({len(ROSTER) - done} remaining)")


def verify_manifest(manifest: dict) -> int:
    ok = 0
    errors: list[str] = []
    for key, arch, _, _ in ROSTER:
        entry = manifest.get(key)
        if not entry:
            errors.append(f"Missing manifest entry: {key}")
            continue
        p = ROOT / entry["path"]
        if not p.exists():
            errors.append(f"Missing portrait file: {entry['path']}")
            continue
        with Image.open(p) as im:
            if im.size != PORTRAIT_SIZE:
                errors.append(f"Portrait {entry['path']} size {im.size} != {PORTRAIT_SIZE}")
            else:
                ok += 1
    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    print(f"VERIFICATION PASSED: All {ok} Molecular Cast archetype portraits ({PORTRAIT_SIZE[0]}x{PORTRAIT_SIZE[1]}) exist and are valid.")
    return 0


def load_flux2_model(quantize: int, full_text_encoder: bool):
    from mflux.models.common.config.model_config import ModelConfig
    from mflux.models.flux2.variants import Flux2Klein

    t0 = time.time()
    model = Flux2Klein(
        quantize=quantize,
        model_config=ModelConfig.flux2_klein_4b(),
        small_text_encoder=not full_text_encoder,
    )
    print(f"Loaded Flux2Klein (quantize={quantize}) in {time.time() - t0:.1f}s.")
    return model


def generate_portraits(args: argparse.Namespace) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()

    only_keys = {k.strip() for k in args.only.split(",") if k.strip()} if args.only else set()
    targets = [r for r in ROSTER if not only_keys or r[0] in only_keys]
    if not targets:
        print("No matching portraits selected.")
        return 1

    print(f"Selected {len(targets)} Molecular Cast portrait(s).")
    model = load_flux2_model(quantize=args.quantize, full_text_encoder=args.full_text_encoder)

    generated = 0
    for key, arch, scene, base_seed in targets:
        out_path = OUT_DIR / f"{key}.webp"
        if out_path.exists() and not args.overwrite:
            print(f"  [SKIP] {out_path.relative_to(ROOT)} already exists.")
            continue

        prompt = f"{HOUSE_STYLE}. Close-up {scene}. {ZERO_TEXT_SUFFIX}"
        seed = base_seed + args.seed_offset
        print(f"[{key} · {arch}] Generating (seed={seed})...")
        t0 = time.time()
        img = model.generate_image(
            seed=seed,
            prompt=prompt,
            num_inference_steps=4,
            height=GEN_SIZE[1],
            width=GEN_SIZE[0],
            guidance=1.0,
        )
        pil_img = img.image.convert("RGB")
        if pil_img.size != PORTRAIT_SIZE:
            pil_img = pil_img.resize(PORTRAIT_SIZE, Image.Resampling.LANCZOS)
        pil_img.save(out_path, format="WEBP", quality=88, method=6)
        kb = out_path.stat().st_size / 1024.0
        dt = time.time() - t0
        print(f"  [OK] {out_path.relative_to(ROOT)} ({PORTRAIT_SIZE[0]}x{PORTRAIT_SIZE[1]}, {kb:.1f} KB, {dt:.1f}s)")

        manifest[key] = {
            "archetype": arch,
            "path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
            "width": PORTRAIT_SIZE[0],
            "height": PORTRAIT_SIZE[1],
            "kb": round(kb, 1),
            "seed": seed,
            "engine": "mflux-flux2-klein-4b",
        }
        save_manifest(manifest)
        generated += 1

    print(f"Done. Generated {generated} Molecular Cast WebP portrait(s) in {OUT_DIR}.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Local M5 Pro mflux generator for Molecular Cast archetype portraits.")
    parser.add_argument("--status", action="store_true", help="Show portrait coverage.")
    parser.add_argument("--verify", action="store_true", help="Verify all manifest WebP files.")
    parser.add_argument("--only", type=str, default="", help="Comma-separated portrait keys to generate.")
    parser.add_argument("--quantize", type=int, choices=[4, 8], default=8, help="MLX quantization bits (default: 8).")
    parser.add_argument("--full-text-encoder", action="store_true", help="Use full 4B Qwen3 text encoder.")
    parser.add_argument("--seed-offset", type=int, default=0, help="Deterministic seed offset.")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate existing WebP files.")
    args = parser.parse_args()

    manifest = load_manifest()
    if args.status:
        print_status(manifest)
        return 0
    if args.verify:
        return verify_manifest(manifest)
    return generate_portraits(args)


if __name__ == "__main__":
    raise SystemExit(main())
