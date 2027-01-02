#!/usr/bin/env python3
"""
Fast 100% local Apple Silicon neural multi-voice TTS generator using kokoro-onnx
for AstroBotanical Studio Ghibli–style Anime Episodes.

Downloads kokoro-v1.0.onnx and voices-v1.0.bin once into .cache/kokoro/ and
synthesizes crisp 24 kHz WAV voice tracks for any list of episode JSON specs.

Usage:
  uv run --python 3.12 --with kokoro-onnx --with soundfile \
    python scripts/astro_botanica/generate_local_tts.py \
      --episodes data/astro_botanica/episodes/vol-02-*.json ...
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from pathlib import Path

import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / ".cache" / "kokoro"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"
VOICES_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"

# Warm Studio Ghibli documentary voice cast mapped cleanly to Kokoro v1.0 voices
SPEAKER_MAP = {
    "narrator": ("af_bella", 0.94),    # warm, lyrical documentary storyteller
    "astronaut": ("bm_george", 0.97),  # calm, measured mission specialist
    "seedling": ("af_sky", 0.98),      # bright, curious, delicate wonder
    "root_cmd": ("am_michael", 0.95),  # grounded, resolute tactical voice
}


def ensure_models() -> tuple[Path, Path]:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    m_path = MODEL_DIR / "kokoro-v1.0.onnx"
    v_path = MODEL_DIR / "voices-v1.0.bin"
    for url, dst in ((MODEL_URL, m_path), (VOICES_URL, v_path)):
        if dst.exists() and dst.stat().st_size > 1_000_000:
            continue
        print(f"Downloading {dst.name}...")
        urllib.request.urlretrieve(url, dst)
        print(f"  Saved {dst.name} ({dst.stat().st_size / 1_048_576:.1f} MB)")
    return m_path, v_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--episodes", nargs="+", required=True, help="Episode JSON paths")
    ap.add_argument("--force", action="store_true", help="Regenerate cached WAV files")
    args = ap.parse_args()

    m_path, v_path = ensure_models()
    kokoro = Kokoro(str(m_path), str(v_path))

    total_gen = 0
    total_skip = 0
    t_all = time.time()

    for ep_arg in args.episodes:
        ep = json.loads(Path(ep_arg).read_text(encoding="utf-8"))
        tts_dir = ROOT / ".cache" / "anime_episodes" / ep["slug"] / "tts"
        tts_dir.mkdir(parents=True, exist_ok=True)
        for sc in ep["scenes"]:
            for idx, line in enumerate(sc.get("dialogue") or []):
                sp = line.get("speaker", "narrator")
                out_wav = tts_dir / f"{sc['id']}_l{idx + 1}_{sp}.wav"
                if out_wav.exists() and out_wav.stat().st_size > 4_000 and not args.force:
                    total_skip += 1
                    continue
                voice_id, speed = SPEAKER_MAP.get(sp, ("af_bella", 0.94))
                samples, sr = kokoro.create(line["text"], voice=voice_id, speed=speed, lang="en-us")
                sf.write(str(out_wav), samples, sr)
                total_gen += 1
        print(f"  [TTS OK] Vol. {ep['volume']:02d} ({ep['accession']})")

    print(f"Local Kokoro TTS complete: {total_gen} generated, {total_skip} cached in {time.time() - t_all:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
