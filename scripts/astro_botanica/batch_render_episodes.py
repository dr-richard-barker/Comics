#!/usr/bin/env python3
"""
Parallel Apple Silicon batch renderer for AstroBotanical Studio Ghibli–style
Animated Episodes. Renders multiple episodes concurrently into staging MP4s
(.cache/anime_episodes/<slug>/<slug>.mp4) while writing lightweight .webp
posters and .vtt subtitles into assets/astro_botanica/videos/, merges all
entries cleanly into data/astro_botanica_videos_manifest.json, and generates
a wave QA contact sheet PNG.

Usage:
  python3 scripts/astro_botanica/batch_render_episodes.py --vols 2-15 --workers 4 --qa-sheet /path/to/qa.png
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
EPISODES_DIR = ROOT / "data" / "astro_botanica" / "episodes"
MANIFEST_PATH = ROOT / "data" / "astro_botanica_videos_manifest.json"
PRODUCE_SCRIPT = ROOT / "scripts" / "astro_botanica" / "produce_anime_episode.py"


def parse_vol_range(spec: str) -> set[int]:
    out: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return out


def render_one(ep_path: Path, force: bool = False) -> tuple[int, str, float, float]:
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    vn = int(ep["volume"])
    slug = ep["slug"]
    staged_mp4 = ROOT / ".cache" / "anime_episodes" / slug / f"{slug}.mp4"
    entry_json = ROOT / ".cache" / "anime_episodes" / slug / "manifest_entry.json"
    if staged_mp4.exists() and entry_json.exists() and staged_mp4.stat().st_size > 1_000_000 and not force:
        ent = json.loads(entry_json.read_text(encoding="utf-8"))
        return vn, slug, staged_mp4.stat().st_size / 1_048_576, float(ent.get("duration_sec", 0.0))

    t0 = time.time()
    cmd = [
        sys.executable,
        str(PRODUCE_SCRIPT),
        "--episode",
        str(ep_path),
        "--staging-mp4",
        "--skip-manifest",
    ]
    if force:
        cmd.append("--force-scenes")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Vol {vn:02d} ({slug}) failed:\n{res.stderr[-800:]}\n{res.stdout[-400:]}")
    ent = json.loads(entry_json.read_text(encoding="utf-8"))
    mb = staged_mp4.stat().st_size / 1_048_576
    print(f"  [DONE] Vol. {vn:02d} ({ep['accession']}) -> {mb:.1f} MB, {ent['duration_sec']:.1f}s (wall {time.time() - t0:.1f}s)", flush=True)
    return vn, slug, mb, float(ent["duration_sec"])


def build_qa_sheet(slugs: list[tuple[int, str]], out_png: Path) -> None:
    if not slugs:
        return
    thumbs = []
    for vn, slug in slugs:
        mp4 = ROOT / ".cache" / "anime_episodes" / slug / f"{slug}.mp4"
        if not mp4.exists():
            continue
        tmp = mp4.parent / "_qa_mid.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", "42", "-i", str(mp4), "-frames:v", "1", str(tmp)],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        thumbs.append(Image.open(tmp).convert("RGB").resize((480, 270), Image.Resampling.LANCZOS))
    if not thumbs:
        return
    cols = 4
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (480 * cols, 270 * rows), (6, 12, 20))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im, (c * 480, r * 270))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    print(f"Saved QA contact sheet ({len(thumbs)} vols): {out_png}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vols", required=True, help="Volume range, e.g. 2-15 or 16-35")
    ap.add_argument("--workers", type=int, default=4, help="Parallel episode renderers")
    ap.add_argument("--force", action="store_true", help="Re-render existing MP4s")
    ap.add_argument("--qa-sheet", help="Optional output path for wave visual QA contact sheet PNG")
    args = ap.parse_args()

    target_vols = parse_vol_range(args.vols)
    ep_files = []
    for p in sorted(EPISODES_DIR.glob("vol-*.json")):
        ep = json.loads(p.read_text(encoding="utf-8"))
        if int(ep["volume"]) in target_vols:
            ep_files.append((int(ep["volume"]), p))
    ep_files.sort(key=lambda x: x[0])

    print(f"Batch rendering {len(ep_files)} episodes (workers={args.workers})...", flush=True)
    t0 = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(render_one, p, args.force): vn for vn, p in ep_files}
        for f in as_completed(futs):
            results.append(f.result())
    results.sort(key=lambda x: x[0])

    # Merge all manifest entries cleanly into data/astro_botanica_videos_manifest.json
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    for vn, slug, mb, dur in results:
        ent = json.loads((ROOT / ".cache" / "anime_episodes" / slug / "manifest_entry.json").read_text(encoding="utf-8"))
        # Preserve any existing YouTube or CDN URL if already present
        prev = manifest.get(str(vn), {})
        for k in ("youtube_id", "youtube_url", "youtube_playlist_url"):
            if prev.get(k):
                ent[k] = prev[k]
        manifest[str(vn)] = ent
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.qa_sheet:
        build_qa_sheet([(vn, slug) for vn, slug, _, _ in results], Path(args.qa_sheet))

    tot_mb = sum(x[2] for x in results)
    print(f"Wave complete: {len(results)} episodes ({tot_mb:.1f} MB staged total) in {time.time() - t0:.1f}s!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
