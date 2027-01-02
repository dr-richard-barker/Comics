#!/usr/bin/env python3
"""
Composes a warm, 48 kHz stereo Studio Ghibli / Joe Hisaishi–inspired chamber
orchestra soundtrack (acoustic grand piano, celesta, warm cello melody, and
lush slow-attack string ensemble with hall reverb) synchronized to a 3-Act
AstroBotanical animated short film.

Usage:
  python3 scripts/astro_botanica/compose_ghibli_score.py \
      --duration 155 --out .cache/anime_episodes/vol-01-osd-7/score_lyria4.wav
"""
from __future__ import annotations

import argparse
import math
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

SR = 48_000


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def synth_piano_note(midi: float, dur: float, vel: float = 0.7) -> np.ndarray:
    """Warm, lyrical acoustic grand piano tone with woody hammer transient & natural harmonic decay."""
    n = max(1, int((dur + 1.4) * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)

    # Slight inharmonicity & unison string chorus (2 strings slightly detuned)
    sig = np.zeros(n, dtype=np.float64)
    harmonics = [(1.0, 1.00, 1.35), (2.0005, 0.44, 2.0), (3.0018, 0.19, 3.1), (4.004, 0.08, 4.5), (5.008, 0.035, 6.2)]
    for mult, amp, decay in harmonics:
        if f0 * mult > 14000:
            continue
        env = np.exp(-t * (decay + 0.018 * max(0.0, midi - 48)))
        sig += amp * env * (
            0.55 * np.sin(2.0 * math.pi * f0 * mult * t)
            + 0.45 * np.sin(2.0 * math.pi * (f0 * mult * 1.0008) * t + 0.4)
        )

    # Soft felt hammer warmth (short filtered thump)
    attack = 1.0 - np.exp(-t / 0.009)
    release_start = int(dur * SR)
    rel = np.ones(n, dtype=np.float64)
    if release_start < n:
        rt = np.arange(n - release_start, dtype=np.float64) / SR
        rel[release_start:] = np.exp(-rt * 2.8)
    sig = sig * attack * rel * vel * 0.24
    return sig


def synth_celesta_note(midi: float, dur: float, vel: float = 0.5) -> np.ndarray:
    """Delicate shimmering Ghibli celesta / music-box bell."""
    n = max(1, int((dur + 1.8) * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    sig = (
        1.0 * np.exp(-t * 1.7) * np.sin(2.0 * math.pi * f0 * t)
        + 0.28 * np.exp(-t * 3.8) * np.sin(2.0 * math.pi * f0 * 2.0 * t)
        + 0.14 * np.exp(-t * 6.5) * np.sin(2.0 * math.pi * f0 * 3.98 * t)
    )
    attack = 1.0 - np.exp(-t / 0.004)
    return sig * attack * vel * 0.13


def synth_string_pad(midis: list[float], dur: float, vel: float = 0.55, swell: float = 0.9) -> tuple[np.ndarray, np.ndarray]:
    """Lush, velvety slow-attack stereo string ensemble pad (bowed violins & cello)."""
    n = max(1, int((dur + 1.8) * SR))
    t = np.arange(n, dtype=np.float64) / SR
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    # Smooth breathy bow envelope
    atk = np.clip(t / max(0.25, swell), 0.0, 1.0)
    atk = atk * atk * (3.0 - 2.0 * atk)
    rel = np.ones(n, dtype=np.float64)
    r0 = int(dur * SR)
    if r0 < n:
        rt = np.arange(n - r0, dtype=np.float64) / SR
        rel[r0:] = np.exp(-rt * 1.75)
    env = atk * rel

    # Gentle expressiveness vibrato (4.9 Hz)
    vib = 1.0 + 0.0022 * np.sin(2.0 * math.pi * 4.9 * t)

    for idx, m in enumerate(midis):
        f0 = midi_to_hz(m)
        # Warm bowed string spectrum (rich low harmonics, soft highs)
        voice_l = np.zeros(n, dtype=np.float64)
        voice_r = np.zeros(n, dtype=np.float64)
        for h_k, h_amp in ((1, 1.0), (2, 0.52), (3, 0.28), (4, 0.14), (5, 0.06)):
            if f0 * h_k > 8500:
                continue
            ph_l = 2.0 * math.pi * np.cumsum(f0 * h_k * 0.9985 * vib) / SR + idx * 0.7
            ph_r = 2.0 * math.pi * np.cumsum(f0 * h_k * 1.0015 * vib) / SR + idx * 1.3
            voice_l += h_amp * np.sin(ph_l)
            voice_r += h_amp * np.sin(ph_r)
        pan = 0.32 + 0.36 * (idx / max(1, len(midis) - 1))
        left += voice_l * (1.0 - pan * 0.45)
        right += voice_r * (0.55 + pan * 0.45)

    # Warm cello/violin body lowpass filter
    b, a = butter(2, 2400.0 / (SR * 0.5), btype="low")
    left = lfilter(b, a, left) * env * vel * (0.095 / max(1, math.sqrt(len(midis))))
    right = lfilter(b, a, right) * env * vel * (0.095 / max(1, math.sqrt(len(midis))))
    return left, right


def synth_cello_melody(midi: float, dur: float, vel: float = 0.6) -> np.ndarray:
    """Expressive lyrical solo cello/horn voice for Act II emotional theme."""
    n = max(1, int((dur + 0.7) * SR))
    t = np.arange(n, dtype=np.float64) / SR
    f0 = midi_to_hz(midi)
    vib_depth = np.clip(t / 0.45, 0.0, 1.0) * 0.0038
    vib = 1.0 + vib_depth * np.sin(2.0 * math.pi * 5.2 * t)
    ph = 2.0 * math.pi * np.cumsum(f0 * vib) / SR
    sig = (
        1.0 * np.sin(ph)
        + 0.62 * np.sin(2 * ph + 0.2)
        + 0.34 * np.sin(3 * ph + 0.4)
        + 0.16 * np.sin(4 * ph)
        + 0.06 * np.sin(5 * ph)
    )
    atk = np.clip(t / 0.16, 0.0, 1.0)
    rel = np.ones(n, dtype=np.float64)
    r0 = int(dur * SR)
    if r0 < n:
        rt = np.arange(n - r0, dtype=np.float64) / SR
        rel[r0:] = np.exp(-rt * 3.8)
    b, a = butter(2, 1650.0 / (SR * 0.5), btype="low")
    return lfilter(b, a, sig) * atk * rel * vel * 0.15


def add_mono(buf_l: np.ndarray, buf_r: np.ndarray, sig: np.ndarray, start_sec: float, pan: float = 0.5) -> None:
    s0 = int(round(start_sec * SR))
    if s0 >= len(buf_l):
        return
    s1 = min(len(buf_l), s0 + len(sig))
    chunk = sig[: s1 - s0]
    buf_l[s0:s1] += chunk * math.cos(pan * math.pi * 0.5)
    buf_r[s0:s1] += chunk * math.sin(pan * math.pi * 0.5)


def add_stereo(buf_l: np.ndarray, buf_r: np.ndarray, sl: np.ndarray, sr: np.ndarray, start_sec: float) -> None:
    s0 = int(round(start_sec * SR))
    if s0 >= len(buf_l):
        return
    s1 = min(len(buf_l), s0 + len(sl))
    buf_l[s0:s1] += sl[: s1 - s0]
    buf_r[s0:s1] += sr[: s1 - s0]


def apply_hall_reverb(left: np.ndarray, right: np.ndarray, wet: float = 0.28) -> tuple[np.ndarray, np.ndarray]:
    """Smooth concert-hall multi-tap stereo reverb with warm damping."""
    taps_l = [(0.037, 0.36), (0.071, 0.28), (0.119, 0.22), (0.183, 0.16), (0.271, 0.11), (0.389, 0.07)]
    taps_r = [(0.043, 0.35), (0.083, 0.27), (0.131, 0.21), (0.197, 0.15), (0.293, 0.10), (0.419, 0.065)]
    rev_l = np.zeros_like(left)
    rev_r = np.zeros_like(right)
    for d_s, g in taps_l:
        off = int(d_s * SR)
        if off < len(left):
            rev_l[off:] += left[:-off] * g + right[:-off] * (g * 0.35)
    for d_s, g in taps_r:
        off = int(d_s * SR)
        if off < len(right):
            rev_r[off:] += right[:-off] * g + left[:-off] * (g * 0.35)

    # Warm high-shelf damping on reverb tail
    b, a = butter(2, 3200.0 / (SR * 0.5), btype="low")
    rev_l = lfilter(b, a, rev_l)
    rev_r = lfilter(b, a, rev_r)
    return left * (1.0 - wet * 0.35) + rev_l * wet, right * (1.0 - wet * 0.35) + rev_r * wet


WORLD_THEMES = {
    "ISS": {"transpose": 0, "bpm": 82.0},           # D major / B minor (warm orbital piano & strings)
    "Moon": {"transpose": -2, "bpm": 74.0},         # C major / A minor (meditative lunar celesta & cello)
    "Mars": {"transpose": -7, "bpm": 78.0},         # G major / E minor (deep heroic brass-warm strings)
    "Polar Analog": {"transpose": 1, "bpm": 76.0},  # Eb major / C minor (crystalline Antarctic winter piano)
    "Suborbital": {"transpose": 5, "bpm": 90.0},    # G major / E minor higher (energetic rising arpeggios)
    "Ground Analog": {"transpose": 3, "bpm": 80.0}, # F major / D minor (curious pastoral chamber piano)
}


def compose_score(
    duration_sec: float,
    out_wav: Path,
    world: str = "ISS",
    act2_start: float | None = None,
    act3_start: float | None = None,
) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    n_total = int((duration_sec + 4.0) * SR)
    L = np.zeros(n_total, dtype=np.float64)
    R = np.zeros(n_total, dtype=np.float64)

    theme = WORLD_THEMES.get(world, WORLD_THEMES["ISS"])
    tr = int(theme["transpose"])
    beat = 60.0 / float(theme["bpm"])
    bar = beat * 4.0

    t_act2 = act2_start if act2_start is not None else duration_sec * 0.34
    t_act3 = act3_start if act3_start is not None else duration_sec * 0.76
    t_coda = duration_sec * 0.90

    # Transpose base D-major / B-minor quartal Hisaishi harmonic palette cleanly per world
    def sh(xs: list[int]) -> list[int]:
        return [x + tr for x in xs]

    prog_act1 = [
        (50 + tr, sh([50, 57, 62, 66, 69]), sh([62, 66, 69, 73, 74, 73, 69, 66])),  # Imaj9
        (47 + tr, sh([47, 54, 59, 62, 66]), sh([59, 62, 66, 69, 71, 69, 66, 62])),  # vi9
        (43 + tr, sh([43, 50, 55, 59, 66]), sh([59, 62, 66, 69, 74, 69, 66, 62])),  # IVmaj9
        (45 + tr, sh([45, 52, 57, 61, 64]), sh([57, 61, 64, 66, 69, 66, 64, 61])),  # V6/9
    ]

    prog_act2 = [
        (47 + tr, sh([47, 54, 59, 62, 69]), sh([59, 66, 62, 69, 71, 69, 66, 62])),
        (43 + tr, sh([43, 50, 55, 59, 66]), sh([55, 62, 59, 66, 69, 66, 62, 59])),
        (50 + tr, sh([50, 57, 62, 66, 73]), sh([62, 69, 66, 73, 74, 73, 69, 66])),
        (42 + tr, sh([42, 49, 54, 57, 64]), sh([57, 61, 64, 69, 73, 69, 64, 61])),
        (40 + tr, sh([40, 47, 52, 55, 62]), sh([55, 59, 62, 66, 67, 66, 62, 59])),
        (45 + tr, sh([45, 52, 57, 62, 64]), sh([57, 62, 64, 69, 73, 69, 64, 61])),
    ]

    # Lyrical cello/piano melody motifs for Act II (relative beat offsets, midi, dur)
    act2_melodies = [
        [(0.0, 66 + tr, 1.5), (1.5, 69 + tr, 0.5), (2.0, 71 + tr, 1.5), (3.5, 69 + tr, 0.5)],
        [(0.0, 66 + tr, 1.0), (1.0, 64 + tr, 1.0), (2.0, 62 + tr, 1.8)],
        [(0.0, 69 + tr, 1.5), (1.5, 73 + tr, 0.5), (2.0, 74 + tr, 1.5), (3.5, 73 + tr, 0.5)],
        [(0.0, 71 + tr, 1.0), (1.0, 69 + tr, 1.0), (2.0, 66 + tr, 1.8)],
        [(0.0, 64 + tr, 1.5), (1.5, 66 + tr, 0.5), (2.0, 67 + tr, 1.5), (3.5, 66 + tr, 0.5)],
        [(0.0, 64 + tr, 1.5), (1.5, 62 + tr, 0.5), (2.0, 61 + tr, 1.8)],
    ]

    n_bars = int(math.ceil(duration_sec / bar))
    for b_idx in range(n_bars):
        t_bar = b_idx * bar
        if t_bar >= duration_sec:
            break

        # Determine dramatic section matching episode's exact 3-Act timeline
        if t_bar < t_act2:
            # ACT I: Delicate orbital awakening (piano arpeggios + twinkling celesta + soft airy pad)
            bass, pad, arp = prog_act1[b_idx % len(prog_act1)]
            add_mono(L, R, synth_piano_note(bass, bar * 0.95, 0.62), t_bar, pan=0.42)
            for step_i, note in enumerate(arp):
                add_mono(L, R, synth_piano_note(note, beat * 0.95, 0.44 + 0.08 * (step_i % 2 == 0)), t_bar + step_i * (beat * 0.5), pan=0.35 + 0.30 * (step_i / 7.0))
            if b_idx >= 2:
                sl, sr = synth_string_pad(pad, bar * 1.05, vel=0.38 if b_idx < 6 else 0.50, swell=1.1)
                add_stereo(L, R, sl, sr, t_bar)
            if b_idx % 2 == 1:
                add_mono(L, R, synth_celesta_note(arp[4] + 12, beat * 2.0, 0.42), t_bar + beat * 2.0, pan=0.68)
                add_mono(L, R, synth_celesta_note(arp[2] + 12, beat * 1.5, 0.35), t_bar + beat * 3.0, pan=0.32)

        elif t_bar < t_act3:
            # ACT II: Stirring Molecular Siege (rich strings + warm cello theme + flowing piano)
            m_idx = b_idx % len(prog_act2)
            bass, pad, arp = prog_act2[m_idx]
            add_mono(L, R, synth_piano_note(bass - 12, bar * 0.9, 0.58), t_bar, pan=0.45)
            add_mono(L, R, synth_piano_note(bass, bar * 0.85, 0.62), t_bar, pan=0.48)
            for step_i, note in enumerate(arp):
                vel = 0.52 if step_i in (0, 3, 4) else 0.38
                add_mono(L, R, synth_piano_note(note, beat * 0.72, vel), t_bar + step_i * (beat * 0.5), pan=0.30 + 0.40 * (step_i / 7.0))
            sl, sr = synth_string_pad(pad + [pad[-1] + 12], bar * 1.08, vel=0.66, swell=0.65)
            add_stereo(L, R, sl, sr, t_bar)
            for off_b, mel_m, mel_d in act2_melodies[m_idx]:
                add_mono(L, R, synth_cello_melody(mel_m, mel_d * beat, vel=0.58), t_bar + off_b * beat, pan=0.56)

        elif t_bar < t_coda:
            # ACT III (Part 1): Cryo-Stasis / Verification (crystalline sparse piano + shimmering celesta)
            bass, pad, arp = prog_act1[b_idx % len(prog_act1)]
            add_mono(L, R, synth_piano_note(bass, bar * 1.1, 0.45), t_bar, pan=0.46)
            for step_i in (0, 2, 4, 6):
                add_mono(L, R, synth_piano_note(arp[step_i] + 12, beat * 1.6, 0.36), t_bar + step_i * (beat * 0.5), pan=0.60 if step_i % 4 else 0.40)
                add_mono(L, R, synth_celesta_note(arp[step_i] + 12, beat * 2.2, 0.44), t_bar + step_i * (beat * 0.5) + 0.04, pan=0.30 if step_i % 4 else 0.72)
            sl, sr = synth_string_pad(pad[1:], bar * 1.1, vel=0.34, swell=1.3)
            add_stereo(L, R, sl, sr, t_bar)

        else:
            # ACT III (Finale): Warm Ghibli Orbital Sunrise Coda (resolving into glowing Imaj9)
            bass, pad, arp = prog_act1[0] if (t_bar + bar * 1.5 >= duration_sec) else prog_act1[b_idx % len(prog_act1)]
            add_mono(L, R, synth_piano_note(bass - 12, bar * 1.2, 0.60), t_bar, pan=0.48)
            add_mono(L, R, synth_piano_note(bass, bar * 1.2, 0.65), t_bar, pan=0.52)
            for step_i, note in enumerate(arp):
                add_mono(L, R, synth_piano_note(note, beat * 1.3, 0.46), t_bar + step_i * (beat * 0.5), pan=0.35 + 0.30 * (step_i / 7.0))
            sl, sr = synth_string_pad(pad + [74 + tr, 78 + tr], bar * 1.25, vel=0.72, swell=0.85)
            add_stereo(L, R, sl, sr, t_bar)
            add_mono(L, R, synth_celesta_note(86 + tr, beat * 3.0, 0.42), t_bar + beat * 1.0, pan=0.62)

    # Apply warm concert-hall reverb and soft limiting
    L, R = apply_hall_reverb(L, R, wet=0.30)
    trim_n = int(duration_sec * SR)
    L, R = L[:trim_n], R[:trim_n]

    # Gentle fade-in (1.0s) and fade-out (4.0s)
    fi = min(trim_n, int(1.0 * SR))
    fo = min(trim_n, int(4.0 * SR))
    L[:fi] *= np.linspace(0.0, 1.0, fi)
    R[:fi] *= np.linspace(0.0, 1.0, fi)
    L[-fo:] *= np.linspace(1.0, 0.0, fo) ** 1.6
    R[-fo:] *= np.linspace(1.0, 0.0, fo) ** 1.6

    peak = max(1e-6, float(np.max(np.abs(np.concatenate([L, R])))))
    gain = 0.86 / peak
    stereo = np.stack([np.tanh(L * gain * 1.05), np.tanh(R * gain * 1.05)], axis=1)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"Composed Studio Ghibli chamber score: {out_wav} ({duration_sec:.1f}s, {out_wav.stat().st_size / 1_048_576:.2f} MB)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--duration", type=float, default=155.0)
    ap.add_argument("--world", default="ISS")
    ap.add_argument("--act2-start", type=float, default=None)
    ap.add_argument("--act3-start", type=float, default=None)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    compose_score(args.duration, Path(args.out), world=args.world, act2_start=args.act2_start, act3_start=args.act3_start)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
