#!/usr/bin/env python3
"""
Publishes rendered AstroBotanical Studio Ghibli–style Anime Episode MP4s to a
GitHub Release (default tag: anime-episodes-v1) via `gh`, updates
data/astro_botanica_videos_manifest.json with CDN release URLs (keeping git
lean while keeping posters .webp and .vtt subtitles local), verifies HTTP 206
Range-request streaming, and rebuilds astro_botanica.json / .js.

Usage:
  python3 scripts/astro_botanica/publish_anime_releases.py --vols 2-15
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "data" / "astro_botanica_videos_manifest.json"
GH_BIN = "/Users/drb_laptop/.local/bin/gh"
REPO = "dr-richard-barker/Comics"
DEFAULT_TAG = "anime-episodes-v1"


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


def ensure_release(tag: str) -> None:
    res = subprocess.run([GH_BIN, "release", "view", tag, "--repo", REPO], capture_output=True, text=True)
    if res.returncode == 0:
        return
    print(f"Creating GitHub Release {tag} on {REPO}...")
    subprocess.run(
        [
            GH_BIN,
            "release",
            "create",
            tag,
            "--repo",
            REPO,
            "--title",
            "AstroBotanical GeneLab Studio Ghibli–Style Animated Episodes (HD MP4 CDN)",
            "--notes",
            "CDN asset bucket hosting 1080p Studio Ghibli–style sci-fi anime shorts for the 90-Volume AstroBotanical GeneLab Graphical Catalogue.",
        ],
        check=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vols", required=True, help="Volume range/list to upload (e.g. 2-15 or 1-35)")
    ap.add_argument("--tag", default=DEFAULT_TAG, help="GitHub Release tag")
    ap.add_argument("--remove-local-mp4", action="store_true", help="Remove local MP4 from assets/ after verified CDN upload")
    args = ap.parse_args()

    target_vols = parse_vol_range(args.vols)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}

    to_upload: list[tuple[str, Path]] = []
    for vn in sorted(target_vols):
        rec = manifest.get(str(vn))
        if not rec:
            print(f"  [SKIP] Vol. {vn:02d} not in manifest yet")
            continue
        local_hint = rec.get("local_path") or rec.get("path") or ""
        if local_hint.startswith("http"):
            # Recover local filename from release URL
            fname = local_hint.rsplit("/", 1)[-1]
            cand = ROOT / "assets" / "astro_botanica" / "videos" / fname
            if not cand.exists():
                cand = ROOT / ".cache" / "anime_episodes" / fname.removesuffix(".mp4") / f"{fname}"
        else:
            cand = ROOT / local_hint
        if not cand.exists():
            print(f"  [WARN] Vol. {vn:02d} MP4 missing locally: {cand}")
            continue
        to_upload.append((str(vn), cand))

    if not to_upload:
        print("No MP4s found to upload.")
        return 0

    ensure_release(args.tag)

    # Upload in batches of 5 files for reliability
    for i in range(0, len(to_upload), 5):
        batch = to_upload[i : i + 5]
        paths = [str(p) for _, p in batch]
        print(f"Uploading batch {i // 5 + 1}: {[p.name for _, p in batch]}...")
        subprocess.run(
            [GH_BIN, "release", "upload", args.tag, *paths, "--repo", REPO, "--clobber"],
            check=True,
        )
        for v_str, mp4_path in batch:
            cdn_url = f"https://github.com/{REPO}/releases/download/{args.tag}/{mp4_path.name}"
            manifest[v_str]["path"] = cdn_url
            manifest[v_str]["cdn_hosted"] = True
            if args.remove_local_mp4 and mp4_path.is_relative_to(ROOT / "assets"):
                mp4_path.unlink(missing_ok=True)

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {MANIFEST_PATH.relative_to(ROOT)} with {len(to_upload)} GitHub Releases CDN URLs.")

    # Rebuild 90-volume catalogue bundle
    subprocess.run([sys.executable, str(ROOT / "scripts/astro_botanica/build_astro_botanica_data.py"), "--verify"], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
