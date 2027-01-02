#!/usr/bin/env python3
"""
Generates all Gemini API media assets for an AstroBotanical Studio Ghibli–style
Hybrid Anime Episode (Track C):
  1. Painted 16:9 Studio Ghibli keyframes via gemini-nano-banana-3
  2. Expressive per-scene voiceovers via gemini-3.8-flash-tts
  3. Continuous 48 kHz stereo orchestral piano/strings score via lyria-4
  4. Fluid 1080p hero anime clips via gemini-omni-1.2-flash (first-frame-to-video)

All outputs are cached cleanly under .cache/anime_episodes/<slug>/ so individual
scenes can be iterated without regenerating unchanged assets.

Usage:
  uv run --python 3.12 --with "google-genai>=3.8.0" --with python-dotenv \
    python scripts/astro_botanica/generate_anime_assets.py \
      --episode data/astro_botanica/episodes/vol-01-osd-7.json \
      [--only keyframes,tts,music,videos] [--force]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
from google import genai

ROOT = Path(__file__).resolve().parents[2]
OMNI_GEN_SCRIPT = Path(
    "/Users/drb_laptop/.gemini/config/plugins/gemini-api/skills/"
    "gemini-omni-flash-api/scripts/video/generate_video.py"
)


def load_key_safely() -> None:
    """Load GEMINI_API_KEY from ~/.env or workspace .env without ever logging it."""
    for p in (Path.home() / ".env", ROOT / ".env"):
        if p.exists():
            load_dotenv(p, override=True)
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY not found in environment or ~/.env")


def generate_keyframe(
    client_beta: genai.Client,
    scene: dict,
    style_bible: str,
    out_path: Path,
    force: bool = False,
) -> Path:
    if out_path.exists() and out_path.stat().st_size > 20_000 and not force:
        print(f"  [SKIP keyframe] {scene['id']} (cached)")
        return out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prompt = f"{scene['keyframe_prompt']} {style_bible}"
    print(f"  [GEN  keyframe] {scene['id']} via gemini-nano-banana-3...")
    t0 = time.time()
    resp = client_beta.interactions.create(
        model="gemini-nano-banana-3",
        input=prompt,
        response_modalities=["image"],
        generation_config={"thinking_level": "medium"},
        response_format={
            "type": "image",
            "aspect_ratio": "16:9",
            "image_size": "2K",
            "mime_type": "image/jpeg",
        },
    )
    img = resp.output_image
    if not img or not img.data:
        raise RuntimeError(f"No image returned for {scene['id']}")
    out_path.write_bytes(base64.b64decode(img.data))
    print(f"  [DONE keyframe] {scene['id']} ({out_path.stat().st_size // 1024} KB in {time.time() - t0:.1f}s)")
    return out_path


def generate_tts_line(
    client_beta: genai.Client,
    text: str,
    voice: str,
    style: str,
    out_path: Path,
    force: bool = False,
) -> Path:
    if out_path.exists() and out_path.stat().st_size > 4_000 and not force:
        print(f"  [SKIP tts] {out_path.name} (cached)")
        return out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"  [GEN  tts] {out_path.name} ({voice})...")
    t0 = time.time()
    resp = client_beta.interactions.create(
        model="gemini-3.8-flash-tts",
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [
                            {
                                "type": "speech_metadata",
                                "style": style,
                            }
                        ],
                    }
                ],
            }
        ],
        response_format={"type": "audio"},
        generation_config={
            "speech_config": [{"voice": voice}],
        },
    )
    aud = resp.output_audio
    if not aud or not aud.data:
        raise RuntimeError(f"No audio returned for {out_path.name}")
    out_path.write_bytes(base64.b64decode(aud.data))
    print(f"  [DONE tts] {out_path.name} ({out_path.stat().st_size // 1024} KB in {time.time() - t0:.1f}s)")
    return out_path


def generate_music(
    client_beta: genai.Client,
    prompt: str,
    out_path: Path,
    force: bool = False,
) -> Path:
    if out_path.exists() and out_path.stat().st_size > 500_000 and not force:
        print(f"  [SKIP music] {out_path.name} (cached)")
        return out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"  [GEN  music] {out_path.name} via lyria-4 (48 kHz stereo WAV)...")
    t0 = time.time()
    resp = client_beta.interactions.create(
        model="lyria-4",
        input=prompt,
        response_format={"type": "audio", "mime_type": "audio/wav"},
    )
    aud = resp.output_audio
    if not aud or not aud.data:
        raise RuntimeError("No audio returned by lyria-4")
    out_path.write_bytes(base64.b64decode(aud.data))
    print(f"  [DONE music] {out_path.name} ({out_path.stat().st_size / 1_048_576:.2f} MB in {time.time() - t0:.1f}s)")
    return out_path


def generate_omni_videos(
    scenes: list[dict],
    kf_dir: Path,
    vid_dir: Path,
    force: bool = False,
    concurrency: int = 3,
) -> None:
    vid_dir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for sc in scenes:
        if sc.get("backend") != "omni_video":
            continue
        out_mp4 = vid_dir / f"{sc['id']}.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 100_000 and not force:
            print(f"  [SKIP video] {sc['id']} (cached)")
            continue
        kf = kf_dir / f"{sc['id']}.jpg"
        if not kf.exists():
            raise FileNotFoundError(f"Missing keyframe for {sc['id']}: {kf}")
        dur = max(3, min(15, int(sc.get("target_duration", 10))))
        jobs.append(
            {
                "prompt": sc["motion_prompt"],
                "first_frame": str(kf),
                "duration": dur,
                "resolution": "1080p",
                "aspect_ratio": "16:9",
                "output": str(out_mp4),
            }
        )

    if not jobs:
        print("  All omni_video hero clips already cached.")
        return

    jobs_path = vid_dir / "_omni_batch_jobs.json"
    jobs_path.write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    print(f"  Launching {len(jobs)} Gemini Omni 1.2 Flash 1080p hero clips (concurrency={concurrency})...")
    cmd = [
        sys.executable,
        str(OMNI_GEN_SCRIPT),
        "--batch",
        str(jobs_path),
        "--concurrency",
        str(concurrency),
        "--timeout",
        "900",
    ]
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Omni batch generation exited with code {res.returncode}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episode", required=True, help="Path to episode JSON specification")
    ap.add_argument(
        "--only",
        default="keyframes,tts,music,videos",
        help="Comma-separated stages: keyframes,tts,music,videos",
    )
    ap.add_argument("--force", action="store_true", help="Regenerate cached files")
    ap.add_argument("--concurrency", type=int, default=3, help="Parallel API requests")
    args = ap.parse_args()

    load_key_safely()
    ep = json.loads(Path(args.episode).read_text(encoding="utf-8"))
    stages = {s.strip().lower() for s in args.only.split(",") if s.strip()}

    cache_dir = ROOT / ".cache" / "anime_episodes" / ep["slug"]
    kf_dir = cache_dir / "keyframes"
    tts_dir = cache_dir / "tts"
    vid_dir = cache_dir / "hero_videos"
    music_path = cache_dir / "score_lyria4.wav"

    client_beta = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})
    scenes = ep["scenes"]
    voices = ep.get("voices", {})
    style_bible = ep.get("style_bible", "")

    if "keyframes" in stages:
        print(f"\n=== Stage 1: Generating {len(scenes)} Studio Ghibli 16:9 Keyframes ===")
        with ThreadPoolExecutor(max_workers=min(4, args.concurrency + 1)) as ex:
            futs = [
                ex.submit(generate_keyframe, client_beta, sc, style_bible, kf_dir / f"{sc['id']}.jpg", args.force)
                for sc in scenes
            ]
            for f in as_completed(futs):
                f.result()

    if "tts" in stages:
        print("\n=== Stage 2: Generating Expressive TTS Voice Tracks (gemini-3.8-flash-tts) ===")
        tasks = []
        for sc in scenes:
            for idx, line in enumerate(sc.get("dialogue") or []):
                sp_key = line.get("speaker", "narrator")
                v_cfg = voices.get(sp_key, {"voice": "Sulafat", "default_style": "warm storyteller"})
                out_wav = tts_dir / f"{sc['id']}_l{idx + 1}_{sp_key}.wav"
                tasks.append((line["text"], v_cfg["voice"], line.get("style") or v_cfg["default_style"], out_wav))
        with ThreadPoolExecutor(max_workers=min(4, args.concurrency + 1)) as ex:
            futs = [
                ex.submit(generate_tts_line, client_beta, txt, vc, st, op, args.force)
                for (txt, vc, st, op) in tasks
            ]
            for f in as_completed(futs):
                f.result()

    if "music" in stages:
        print("\n=== Stage 3: Generating Continuous 48 kHz Orchestral Score (lyria-4) ===")
        generate_music(client_beta, ep["music_prompt"], music_path, force=args.force)

    if "videos" in stages:
        print("\n=== Stage 4: Generating Fluid 1080p Hero Anime Clips (gemini-omni-1.2-flash) ===")
        generate_omni_videos(scenes, kf_dir, vid_dir, force=args.force, concurrency=args.concurrency)

    print(f"\nAll requested stages ({', '.join(sorted(stages))}) complete! Cache: {cache_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
