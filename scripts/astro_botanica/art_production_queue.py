#!/usr/bin/env python3
"""
Deterministic Art Production Queue & Prompt Generator for AstroBotanical GeneLab Graphical Catalogue.

Priority Order:
  1. Tier 'covers' : Remaining 90-Volume Tankobon Cover Plates (900x1200, 3:4 vertical)
  2. Tier 'cast'   : 6 Recurring CoSE Cast Trading-Card Portraits (600x600, 1:1 square)
  3. Tier 'acts'   : 270 Act Key-Art Plates across all 90 Volumes (1400x788, 16:9 widescreen)

Usage:
  python3 scripts/astro_botanica/art_production_queue.py --status
  python3 scripts/astro_botanica/art_production_queue.py --next 10 --tier covers
  python3 scripts/astro_botanica/art_production_queue.py --next 6 --tier cast
  python3 scripts/astro_botanica/art_production_queue.py --next 9 --tier acts --json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
AB_JSON = ROOT / "data" / "astro_botanica" / "astro_botanica.json"
CONCEPTS_JSON = ROOT / "data" / "concepts.json"
COVERS_MANIFEST = ROOT / "data" / "astro_botanica_covers_manifest.json"
CAST_MANIFEST = ROOT / "data" / "cast_portraits_manifest.json"
ACTS_MANIFEST = ROOT / "data" / "astro_botanica_acts_manifest.json"
PAGES_MANIFEST = ROOT / "data" / "astro_botanica_pages_manifest.json"


def load_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def build_cover_prompt(vol: dict) -> str:
    vnum = vol["volume"]
    acc = vol["accession"]
    world = vol.get("world") or "ISS"
    org = vol.get("organism_short") or vol.get("organism") or "Arabidopsis thaliana"
    hw = vol.get("hardware_short") or vol.get("hardware") or "NASA spaceflight growth chamber"
    domain = vol.get("study_domain") or "Microgravity & Gravitropism"
    cast_syms = [
        c["symbol"]
        for c in (vol.get("molecular_cast") or [])
        if c.get("symbol") and " " not in c["symbol"] and not c["symbol"].endswith("…")
    ][:2]
    mol_note = (
        f"luminous bioluminescent molecular aura evoking {', '.join(cast_syms)} signaling"
        if cast_syms
        else "glowing bioluminescent cellular signaling ribbons"
    )

    world_scene = {
        "ISS": "inside the International Space Station overlooking a glowing curved sapphire Earth through an orbital cupola window",
        "Moon": "inside a lunar research biodome overlooking jagged dark grey Apollo lunar regolith craters and a brilliant blue Earthrise in a starry black sky",
        "Mars": "inside a pressurized Martian analog geodesic greenhouse overlooking rust-orange canyon buttes and twin moons in a deep dusk sky",
        "Polar Analog": "inside the glowing EDEN ISS Antarctic container greenhouse surrounded by blue-white polar ice shelves and emerald-cyan aurora borealis ribbons",
        "Suborbital": "aboard a sleek supersonic parabolic research aircraft and sounding rocket payload bay arcing above Earth's glowing stratosphere",
        "Ground Analog": "inside a high-tech NASA space radiation and hypobaric chamber laboratory illuminated by dramatic cyan and violet collimator beams",
    }.get(world, "inside an orbital space biology laboratory overlooking glowing sapphire Earth")

    return (
        f"Vertical 3:4 portrait Japanese seinen sci-fi manga tankobon cover illustration (ab_vol{vnum:02d}_cover), "
        f"colorful modern Marvel meets Makoto Yukimura / Planetes cosmic comic book art, crisp black sumi-ink linework, "
        f"cel-shaded dramatic lighting. Scene ({acc}, {domain}): {world_scene}, an expressive space biologist astronaut "
        f"tends vibrant {org} specimens flourishing inside {hw} while weightless roots and leaves radiate a {mol_note}. "
        f"Full-bleed edge-to-edge 3:4 portrait artwork filling 100% of the canvas with ZERO black letterbox bars, borders, or margins, using natural deep atmospheric space/shadow depth near the top and bottom edges. "
        f"STRICTLY NO TEXT, NO WORDS, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere in the image."
    )


def build_cast_prompt(ch: dict) -> str:
    cid = ch["id"]
    details = {
        "doc-b": "expressive friendly male space systems biologist with tousled brown hair, smart cyan AR telemetry glasses, NASA/CoSE blue flight vest over crisp white lab coat, holding a glowing 3D holographic DNA and plant multi-omics projection inside an orbital greenhouse",
        "sprout": "heroic adorable anthropomorphic Arabidopsis thaliana seedling phytonaut character with vibrant emerald rosette leaf cape, glowing bioluminescent GFP leaf veins, expressive determined eyes, and delicate white root-hair boots floating inside a zero-gravity water bubble aboard the ISS",
        "myco": "mystical solarpunk cosmic fungal mycelium bio-architect character with a glowing amber-gold bioluminescent mushroom cap cloak and weaving golden hyphal threads binding dark lunar regolith crystals into living bricks beneath Earthrise",
        "statolith": "charismatic faceted violet-and-gold crystalline amyloplast starch-crystal gravity-compass character floating weightlessly inside a luminous emerald plant root columella cell surrounded by shimmering actin filaments and golden auxin starlight",
        "pixel": "sleek expressive cyan-and-white hovering AI hologram companion drone with glowing friendly teal digital eyes, projecting a 3D multi-omics volcano plot and laminar airflow streamlines inside an orbital space lab",
        "astra": "confident female astronaut physiologist and space farmer in a detailed white-and-crimson Artemis/ISS flight suit with open helmet visor, braided hair, warm determined expression, tending a floating vine of ripe red dwarf space tomatoes in the ISS cupola",
    }.get(cid, f"{ch['name']}, {ch['role']} ({ch['species']})")

    return (
        f"Square 1:1 collector comic book character trading-card portrait (cast_{cid}), "
        f"high-craft colorful Marvel meets anime/manga character illustration, crisp sumi-ink outlines, rich multi-tone cel shading, "
        f"vibrant rim lighting: {details}. STRICTLY NO TEXT, NO WORDS, NO LETTERS, NO NUMBERS, NO WATERMARKS anywhere in the image."
    )


def build_act_prompt(vol: dict, act_num: int) -> str:
    vnum = vol["volume"]
    acc = vol["accession"]
    org = vol.get("organism_short") or vol.get("organism") or "Arabidopsis thaliana"
    hw = vol.get("hardware_short") or vol.get("hardware") or "orbital growth chamber"
    world = vol.get("world") or "ISS"

    if act_num == 1:
        beat = f"Act I Deployment: spacecraft arrival and astronaut crew activating {hw} with freshly hydrated {org} specimens in {world}"
    elif act_num == 2:
        beat = f"Act II Molecular Cascade: dramatic dual-scale cutaway of {org} inside {hw} confronting {vol.get('study_domain', 'microgravity')} stress with glowing bioluminescent DNA, chromatin, and cellular signaling shields"
    else:
        beat = f"Act III Fixation & Discovery: astronaut performing on-orbit KFT sample fixation alongside a space scientist decoding glowing multi-omics expression holograms of resilient {org} overlooking Earth"

    return (
        f"Widescreen 16:9 comic book chapter frontispiece illustration (ab_vol{vnum:02d}_act{act_num}), "
        f"high-craft colorful seinen manga meets modern Marvel sci-fi graphic novel splash art, crisp black sumi-ink linework, "
        f"luminous cel-shaded cosmic colors ({acc}): {beat}. Leave clean darker space in corners for chapter title overlays. "
        f"STRICTLY NO TEXT, NO WORDS, NO LETTERS, NO NUMBERS, NO SPEECH BUBBLES, NO WATERMARKS anywhere in the image."
    )


def collect_queues() -> dict[str, list[dict]]:
    ab = load_json(AB_JSON)
    concepts = load_json(CONCEPTS_JSON)
    cov_m = load_json(COVERS_MANIFEST)
    cast_m = load_json(CAST_MANIFEST)
    acts_m = load_json(ACTS_MANIFEST)

    volumes = sorted(ab.get("volumes") or [], key=lambda v: v["volume"])

    missing_covers = []
    for v in volumes:
        vkey = str(v["volume"])
        if vkey not in cov_m:
            missing_covers.append(
                {
                    "tier": "covers",
                    "volume": v["volume"],
                    "accession": v["accession"],
                    "title": v["title"],
                    "target_size": "900x1200",
                    "aspect_ratio": "3:4",
                    "prompt": build_cover_prompt(v),
                }
            )

    missing_cast = []
    for ch in concepts.get("cast") or []:
        cid = ch["id"].lower()
        if cid not in cast_m:
            missing_cast.append(
                {
                    "tier": "cast",
                    "id": cid,
                    "name": ch["name"],
                    "role": ch["role"],
                    "target_size": "600x600",
                    "aspect_ratio": "1:1",
                    "prompt": build_cast_prompt(ch),
                }
            )

    missing_acts = []
    for v in volumes:
        vkey = str(v["volume"])
        v_acts_done = acts_m.get(vkey) or {}
        for act_num in (1, 2, 3):
            if str(act_num) not in v_acts_done:
                missing_acts.append(
                    {
                        "tier": "acts",
                        "volume": v["volume"],
                        "act_num": act_num,
                        "accession": v["accession"],
                        "title": v["title"],
                        "target_size": "1400x788",
                        "aspect_ratio": "16:9",
                        "prompt": build_act_prompt(v, act_num),
                    }
                )

    return {"covers": missing_covers, "cast": missing_cast, "acts": missing_acts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", action="store_true", help="Print overall art completion status across all tiers")
    parser.add_argument("--next", type=int, default=0, help="Emit the next N highest-priority queued items")
    parser.add_argument("--tier", choices=["all", "covers", "cast", "acts"], default="all", help="Filter queue tier")
    parser.add_argument("--json", action="store_true", help="Output queued items as JSON")
    args = parser.parse_args()

    cov_m = load_json(COVERS_MANIFEST)
    cast_m = load_json(CAST_MANIFEST)
    acts_m = load_json(ACTS_MANIFEST)
    pages_m = load_json(PAGES_MANIFEST)

    acts_done = sum(len(d) for d in acts_m.values())
    pages_done = sum(len(d) for d in pages_m.values())
    queues = collect_queues()

    if args.status or not args.next:
        print("=== ASTROBOTANICAL & COSE ART PRODUCTION QUEUE STATUS ===")
        print(f"  Priority 1 · 90-Vol Tankobon Covers (900x1200) : {len(cov_m):3d} / 90  ({len(queues['covers'])} remaining)")
        print(f"  Priority 2 · CoSE Cast Portraits    (600x600)  : {len(cast_m):3d} / 6   ({len(queues['cast'])} remaining)")
        print(f"  Priority 3 · 90-Vol Act Plates      (1400x788) : {acts_done:3d} / 270 ({len(queues['acts'])} remaining)")
        print(f"  Bonus      · Interior Splash Plates (1400x788) : {pages_done:3d} / 2713")
        if not args.next:
            return 0

    if args.tier == "all":
        combined = queues["covers"] + queues["cast"] + queues["acts"]
    else:
        combined = queues[args.tier]

    batch = combined[: args.next]
    if args.json:
        print(json.dumps(batch, indent=2, ensure_ascii=False))
    else:
        for idx, item in enumerate(batch, start=1):
            if item["tier"] == "covers":
                hdr = f"[{idx}] COVER Vol. {item['volume']:02d} ({item['accession']}) — {item['title']}"
            elif item["tier"] == "cast":
                hdr = f"[{idx}] CAST '{item['id']}' — {item['name']} ({item['role']})"
            else:
                hdr = f"[{idx}] ACT Vol. {item['volume']:02d} Act {item['act_num']} ({item['accession']}) — {item['title']}"
            print(hdr)
            print(f"    Target: {item['target_size']} ({item['aspect_ratio']})")
            print(f"    Prompt: {item['prompt']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
