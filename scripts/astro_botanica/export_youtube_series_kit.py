#!/usr/bin/env python3
"""
Builds ready-to-upload YouTube Series Kits for AstroBotanical Animated Episodes
and links uploaded YouTube video / playlist IDs back into
data/astro_botanica_videos_manifest.json for the GitHub Pages Cinema Theatre.

Outputs (under .cache/youtube_series/ — zero git bloat, easy drag-and-drop into YouTube Studio):
  - youtube_upload_manifest.csv (Title, Playlist, Description w/ Chapters, Tags, MP4, Thumb JPG, SRT)
  - upload_cards/vol-XX-<acc>.txt (copy-paste YouTube Studio metadata card)
  - thumbnails/vol-XX-<acc>-thumb.jpg (1280x720 YouTube JPG thumbnail)
  - captions/vol-XX-<acc>.srt (YouTube SRT closed captions converted from .vtt)

Linking uploaded YouTube URLs/IDs back into GitHub Pages:
  python3 scripts/astro_botanica/export_youtube_series_kit.py --link-csv youtube_links.csv
  # or single episode:
  python3 scripts/astro_botanica/export_youtube_series_kit.py --link 1 dQw4w9WgXcQ --playlist PLxxxx
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "data" / "astro_botanica_videos_manifest.json"
DATA_JSON = ROOT / "data" / "astro_botanica" / "astro_botanica.json"
YT_KIT_DIR = ROOT / ".cache" / "youtube_series"
SITE_BASE = "https://dr-richard-barker.github.io/Comics/"


def arc_name(vol_num: int) -> str:
    if vol_num <= 15:
        return "AstroBotanical GeneLab — Arc I: Foundations (Vols. 01–15)"
    if vol_num <= 35:
        return "AstroBotanical GeneLab — Arc II: Deep Space Ag (Vols. 16–35)"
    if vol_num <= 50:
        return "AstroBotanical GeneLab — Arc III: Multi-Omics (Vols. 36–50)"
    if vol_num <= 68:
        return "AstroBotanical GeneLab — Arc IV: Frontier (Vols. 51–68)"
    return "AstroBotanical GeneLab — Arc V: Special Chronicles (Vols. 69–90)"


def fmt_yt_ts(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60}:{s % 60:02d}"


def vtt_to_srt(vtt_text: str) -> str:
    lines = vtt_text.splitlines()
    out = []
    for ln in lines:
        if ln.strip() == "WEBVTT":
            continue
        # Convert 00:00:01.150 --> 00:00:15.110 to SRT comma format
        ln = re.sub(r"(\d{2}:\d{2}:\d{2})\.(\d{3})", r"\1,\2", ln)
        out.append(ln)
    return "\n".join(out).strip() + "\n"


def extract_yt_id(val: str) -> str:
    val = (val or "").strip()
    m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})", val)
    return m.group(1) if m else val


def export_kit() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    corpus = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    vols_by_num = {int(v["volume"]): v for v in corpus["volumes"]}

    cards_dir = YT_KIT_DIR / "upload_cards"
    thumbs_dir = YT_KIT_DIR / "thumbnails"
    caps_dir = YT_KIT_DIR / "captions"
    for d in (cards_dir, thumbs_dir, caps_dir):
        d.mkdir(parents=True, exist_ok=True)

    csv_rows = []
    for v_str, rec in sorted(manifest.items(), key=lambda kv: int(kv[0])):
        vn = int(v_str)
        vol = vols_by_num.get(vn, {})
        acc = rec.get("accession") or vol.get("accession") or ""
        slug = f"vol-{vn:02d}-{acc.lower().replace('_', '-')}"
        title_clean = vol.get("title") or rec.get("title", "").split(" — ")[0]
        yt_title = f"Vol. {vn:02d}: {title_clean} | NASA OSDR {acc} [AstroBotanical Anime]"[:100]
        playlist = arc_name(vn)

        chapters_lines = "\n".join(
            f"{fmt_yt_ts(ch.get('start_sec', 0))} {ch.get('label', '')}"
            for ch in (rec.get("chapters") or [])
        )
        cast_syms = ", ".join(c.get("symbol", "") for c in (vol.get("molecular_cast") or [])[:5])
        reader_url = f"{SITE_BASE}#tab=astro-botanica&vol={vn}&page=1"
        osdr_url = vol.get("osdr_url") or f"https://osdr.nasa.gov/bio/repo/data/studies/{acc}"
        citation = rec.get("citation") or vol.get("publication") or ""

        desc = (
            f"Studio Ghibli–inspired space botany animated episode adapting NASA Open Science Data Repository study {acc} ({vol.get('organism_short', 'Spaceflight Plants')} · {vol.get('hardware_short', vol.get('world', 'ISS'))}).\n\n"
            f"Interactive 32-page storyboard, cross-mission gene tracker & K–12 quiz:\n{reader_url}\n\n"
            f"Raw NASA OSDR Dataset ({acc}):\n{osdr_url}\n\n"
            f"CHAPTERS:\n{chapters_lines}\n\n"
            f"KEY MOLECULAR ACTORS: {cast_syms}\n"
            f"PRIMARY SCIENTIFIC CITATION: {citation}\n\n"
            f"Created by Dr. Richard Barker · Collaborative Science Environment (CoSE)\n"
            f"#AstroBotany #NASA #OSDR #GeneLab #SpaceBiology #PlantScience #SciFiAnime #StudioGhibliStyle #{acc.replace('-', '')}"
        )
        tags = f"AstroBotany, NASA OSDR, {acc}, Space Biology, GeneLab, {vol.get('organism_short', 'Arabidopsis')}, {vol.get('world', 'ISS')}, Science Anime, Studio Ghibli Style, CoSE, Dr Richard Barker"

        # Export 1280x720 YouTube JPG thumbnail
        poster_src = ROOT / (rec.get("poster") or "")
        thumb_dst = thumbs_dir / f"{slug}-thumb.jpg"
        if poster_src.exists():
            Image.open(poster_src).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(thumb_dst, "JPEG", quality=92)

        # Export YouTube SRT captions
        vtt_src = ROOT / (rec.get("subtitles_vtt") or "")
        srt_dst = caps_dir / f"{slug}.srt"
        if vtt_src.exists():
            srt_dst.write_text(vtt_to_srt(vtt_src.read_text(encoding="utf-8")), encoding="utf-8")

        # Locate local MP4 for upload convenience
        mp4_loc = ROOT / (rec.get("local_path") or f".cache/anime_episodes/{slug}/{slug}.mp4")
        if not mp4_loc.exists():
            mp4_loc = ROOT / f"assets/astro_botanica/videos/{slug}.mp4"

        card_path = cards_dir / f"{slug}.txt"
        card_path.write_text(
            f"TITLE:\n{yt_title}\n\nPLAYLIST:\n{playlist}\n\nMP4 FILE:\n{mp4_loc}\n\nTHUMBNAIL:\n{thumb_dst}\n\nCAPTIONS (.SRT):\n{srt_dst}\n\nTAGS:\n{tags}\n\nDESCRIPTION:\n{desc}\n",
            encoding="utf-8",
        )
        csv_rows.append({
            "volume": vn,
            "accession": acc,
            "playlist": playlist,
            "youtube_title": yt_title,
            "mp4_path": str(mp4_loc),
            "thumbnail_jpg": str(thumb_dst),
            "captions_srt": str(srt_dst),
            "youtube_id": rec.get("youtube_id", ""),
            "youtube_playlist_url": rec.get("youtube_playlist_url", ""),
        })

    csv_path = YT_KIT_DIR / "youtube_upload_manifest.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["volume", "accession", "playlist", "youtube_title", "mp4_path", "thumbnail_jpg", "captions_srt", "youtube_id", "youtube_playlist_url"])
        w.writeheader()
        w.writerows(csv_rows)

    print(f"Exported YouTube Series Kit for {len(csv_rows)} episodes to {YT_KIT_DIR.relative_to(ROOT)}/")
    print(f"  Upload sheet: {csv_path}")
    return 0


def link_youtube(vol_num: int | None, yt_val: str | None, playlist_url: str | None, link_csv: Path | None) -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    updated = 0

    def apply_one(v_int: int, yid_raw: str, pl_raw: str) -> None:
        nonlocal updated
        rec = manifest.get(str(v_int))
        if not rec:
            return
        yid = extract_yt_id(yid_raw)
        if yid:
            rec["youtube_id"] = yid
            rec["youtube_url"] = f"https://www.youtube.com/watch?v={yid}"
            updated += 1
        if pl_raw:
            rec["youtube_playlist_url"] = pl_raw.strip()

    if vol_num and yt_val:
        apply_one(vol_num, yt_val, playlist_url or "")

    if link_csv and link_csv.exists():
        with link_csv.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("volume") and row.get("youtube_id"):
                    apply_one(int(row["volume"]), row["youtube_id"], row.get("youtube_playlist_url") or (playlist_url or ""))

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Linked {updated} YouTube episode IDs in {MANIFEST_PATH.relative_to(ROOT)}")
    subprocess.run([sys.executable, str(ROOT / "scripts/astro_botanica/build_astro_botanica_data.py"), "--verify"], check=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", action="store_true", help="Export YouTube thumbnails, SRT captions, upload cards & CSV")
    ap.add_argument("--link", nargs=2, metavar=("VOL", "YOUTUBE_ID_OR_URL"), help="Link a single YouTube video ID to a volume")
    ap.add_argument("--playlist", default="", help="Optional YouTube playlist URL")
    ap.add_argument("--link-csv", help="CSV with columns volume,youtube_id[,youtube_playlist_url]")
    args = ap.parse_args()

    if args.link or args.link_csv:
        v_num = int(args.link[0]) if args.link else None
        yt_v = args.link[1] if args.link else None
        return link_youtube(v_num, yt_v, args.playlist, Path(args.link_csv) if args.link_csv else None)
    return export_kit()


if __name__ == "__main__":
    raise SystemExit(main())
