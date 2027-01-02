#!/usr/bin/env python3
"""
Compiles scientifically faithful 6-scene Studio Ghibli–style Anime Episode
director manifests (data/astro_botanica/episodes/vol-XX-<acc>.json) from
each volume's verified 32-page markdown script (docs/astro-botanica/volumes/*.md)
and live NASA OSDR metadata (data/astro_botanica/astro_botanica.json).

Never overwrites hand-crafted flagship episodes (such as vol-01-osd-7.json)
unless --force is explicitly passed.

Usage:
  python3 scripts/astro_botanica/compile_episode_scripts.py --vols 2-35
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_JSON = ROOT / "data" / "astro_botanica" / "astro_botanica.json"
EPISODES_DIR = ROOT / "data" / "astro_botanica" / "episodes"


def clean_speech(s: str) -> str:
    """Normalizes text for natural, crystal-clear spoken TTS narration (zero markdown/ellipses)."""
    s = re.sub(r"[`*_#]", "", s or "")
    s = re.sub(r"\s*\([^)]*https?://[^)]*\)", "", s)
    s = re.sub(r"https?://\S+", "", s)
    s = s.replace("…", ".").replace("...", ".")
    s = s.replace("—", " — ").replace("–", " to ")
    s = s.replace("≥", "at least ").replace("≤", "at most ").replace("×", " times ")
    s = s.replace("μg", "microgravity").replace("µg", "microgravity").replace("0g", "zero-G").replace("1g", "one-G")
    s = s.replace("CO₂", "carbon dioxide").replace("CO2", "carbon dioxide").replace("O₂", "oxygen").replace("H₂O₂", "hydrogen peroxide")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clean_ascii_hud(s: str, max_len: int = 72) -> str:
    """ASCII-safe HUD label with zero missing macOS font glyphs."""
    s = re.sub(r"[`*_]", "", s or "")
    s = (
        s.replace("≥", ">=")
        .replace("≤", "<=")
        .replace("×", "x")
        .replace("→", "->")
        .replace("↑", "UP")
        .replace("↓", "DOWN")
        .replace("…", "")
        .replace("—", "-")
        .replace("–", "-")
        .replace("μ", "u")
        .replace("µ", "u")
    )
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return s


def take_sentences(text: str, max_words: int = 34) -> str:
    text = clean_speech(text)
    if not text:
        return ""
    sents = re.split(r"(?<=[.!?])\s+", text)
    out: list[str] = []
    wc = 0
    for sent in sents:
        sent = sent.strip()
        if not sent:
            continue
        w = len(sent.split())
        if out and wc + w > max_words:
            break
        out.append(sent)
        wc += w
        if wc >= max_words - 6:
            break
    res = " ".join(out).strip()
    words = res.split()
    if len(words) > max_words + 6:
        res = " ".join(words[:max_words]).rstrip(",;:-") + "."
    if res and res[-1] not in ".!?":
        res += "."
    return res


def extract_script_beats(md_text: str) -> dict[str, Any]:
    """Extracts authentic narration lines, short character quotes, Japanese SFX, and Mission Debrief from vol-XX.md."""
    narrations: dict[int, list[str]] = {1: [], 2: [], 3: []}
    dialogues: dict[int, list[tuple[str, str]]] = {1: [], 2: [], 3: []}
    sfx_by_act: dict[int, list[str]] = {1: [], 2: [], 3: []}
    debrief_lines: list[str] = []

    cur_act = 1
    in_debrief = False
    for raw_line in (md_text or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^##\s*4\.\s*Mission Debrief", line, re.I) or "Mission Debrief" in line and line.startswith("##"):
            in_debrief = True
            continue
        if in_debrief:
            if line.startswith("## ") or line.startswith("```"):
                in_debrief = False
                continue
            m_b = re.match(r"^-\s*\*\*([^*]+)\*\*:?\s*(.+)$", line)
            if m_b:
                debrief_lines.append(f"{m_b.group(1).strip().rstrip(':')}: {m_b.group(2).strip()}")
            continue

        # Detect act transitions
        m_act = re.search(r"\bAct\s+(I{1,3}|[123])\b", line, re.I)
        if m_act and (line.startswith("###") or line.startswith("##")):
            tok = m_act.group(1).upper()
            cur_act = {"I": 1, "II": 2, "III": 3, "1": 1, "2": 2, "3": 3}.get(tok, cur_act)

        # Narration lines
        m_nar = re.search(r"\*\*NARRATION[^*]*\*\*:?\s*[\"“]?([^\"”\n]+)[\"”]?", line, re.I)
        if m_nar:
            txt = clean_speech(m_nar.group(1).strip().strip('"\'“”'))
            if 22 <= len(txt) <= 260:
                narrations[cur_act].append(txt)

        # Dialogue lines
        m_dlg = re.search(r"\*\*DIALOGUE\s*\(([^)]+)\)\*\*:?\s*[\"“]?([^\"”\n]+)[\"”]?", line, re.I)
        if not m_dlg:
            m_dlg = re.search(r"\*\*([A-Z][A-Za-z0-9\s\-_.:/]{2,28})\*\*:?\s*[\"“]([^\"”]{12,150})[\"”]", line)
        if m_dlg:
            sp = clean_ascii_hud(m_dlg.group(1), 26)
            txt = clean_speech(m_dlg.group(2).strip().strip('"\'“”'))
            if 14 <= len(txt) <= 130 and "NARRATION" not in sp.upper() and "CAPTION" not in sp.upper():
                dialogues[cur_act].append((sp, txt))

        # Japanese SFX stamps
        m_sfx = re.search(r"\*\*SFX\*\*:?\s*`?([^\s`(]+)", line, re.I)
        if m_sfx:
            st = m_sfx.group(1).strip("`*")
            if any("\u3040" <= ch <= "\u30ff" for ch in st):
                sfx_by_act[cur_act].append(st[:8])

    return {
        "narrations": narrations,
        "dialogues": dialogues,
        "sfx": sfx_by_act,
        "debrief": debrief_lines,
    }


def pick_world_hero_fx(world: str, domain: str) -> tuple[str, str]:
    """Returns (opening_fx, climax_fx) matched to environment & biological domain."""
    w = (world or "ISS").lower()
    d = (domain or "").lower()
    if "moon" in w:
        open_fx = "lunar_dust_glow"
    elif "mars" in w:
        open_fx = "martian_horizon"
    elif "polar" in w:
        open_fx = "polar_aurora"
    elif "suborbital" in w:
        open_fx = "suborbital_arc"
    elif "ground" in w:
        open_fx = "lab_cleanroom"
    else:
        open_fx = "orbital_sunrise"

    if "light" in d or "photo" in d:
        climax_fx = "hy5_photon_compass"
    elif "radiation" in d or "dna" in d:
        climax_fx = "radiation_shield_fx"
    elif "regolith" in d or "root" in d or "gravity" in d or "microgravity" in d:
        climax_fx = "tch4_xyloglucan_siege"
    else:
        climax_fx = "botanical_energy_fx"
    return open_fx, climax_fx


def pick_cameo_voice(speaker_name: str, world: str) -> tuple[str, str]:
    low = (speaker_name or "").lower()
    if any(k in low for k in ("dr.", "ferl", "paul", "scientist", "research", "analyst", "brandizzi", "angelos", "kwan")):
        return "astronaut", "calm, thoughtful mission scientist"
    if any(k in low for k in ("commander", "root", "dreb", "hy5", "wrky", "sog1", "rad51", "tch")):
        return "root_cmd", "quiet, resolute, steady commander"
    return "seedling", "curious, delicate, expressive wonder"


def clean_cast_cards(vol: dict[str, Any]) -> list[dict[str, str]]:
    """Extracts up to 4 clean, non-truncated molecular/study actors for the Act II Cast Board."""
    out = []
    seen = set()
    for c in vol.get("molecular_cast") or []:
        sym = clean_ascii_hud(c.get("symbol") or "", 20)
        if not sym or sym.lower() in seen:
            continue
        seen.add(sym.lower())
        direction = (c.get("direction") or "neutral").lower()
        role = clean_ascii_hud(c.get("role") or "Study Actor", 30)
        desc = clean_ascii_hud(c.get("description") or "", 74)
        out.append({"symbol": sym, "direction": direction, "role": role, "desc": desc})
        if len(out) >= 4:
            break
    return out


def clean_metrics_rows(vol: dict[str, Any], debrief: list[str]) -> list[dict[str, str]]:
    """Builds up to 5 crisp quantitative/finding rows for Scene 5 OSDR Evidence Ledger."""
    rows: list[dict[str, str]] = []
    # Prefer debrief_tables if present
    for tbl in vol.get("debrief_tables") or []:
        headers = tbl.get("headers") or []
        for r in (tbl.get("rows") or [])[:5]:
            if len(r) >= 2:
                k = clean_ascii_hud(r[0], 24)
                v = clean_ascii_hud(" | ".join(r[1:3]), 64)
                if k and v:
                    rows.append({"label": k, "detail": v, "trend": "up" if "up" in v.lower() else ("down" in v.lower() and "down" or "neutral")})
        if rows:
            break

    # Otherwise pull concise Mission Debrief bullet takeaways
    if not rows and debrief:
        for dl in debrief[:5]:
            if ":" in dl:
                k, v = dl.split(":", 1)
                rows.append({"label": clean_ascii_hud(k, 26), "detail": clean_ascii_hud(v, 76), "trend": "neutral"})

    # Fallback to key_metrics
    if not rows:
        for km in (vol.get("key_metrics") or [])[:5]:
            rows.append({
                "label": clean_ascii_hud(km.get("label") or "Metric", 26),
                "detail": clean_ascii_hud(km.get("detail") or km.get("value") or "", 76),
                "trend": (km.get("trend") or "neutral").lower(),
            })

    return rows[:5]


def compile_volume_episode(vol: dict[str, Any], next_vol: dict[str, Any] | None) -> dict[str, Any]:
    vnum = int(vol["volume"])
    acc = vol["accession"]
    slug = f"vol-{vnum:02d}-{acc.lower().replace('_', '-')}"
    world = vol.get("world") or "ISS"
    domain = vol.get("study_domain") or "Spaceflight Botany"
    organism = clean_ascii_hud(vol.get("organism_short") or vol.get("organism") or "Arabidopsis thaliana", 46)
    hardware = clean_ascii_hud(vol.get("hardware_short") or vol.get("hardware") or "Orbital Flight Hardware", 46)
    title = clean_ascii_hud(vol.get("title") or f"Volume {vnum}", 64)

    # Read full volume markdown script for rich authentic narration & dialogue
    raw_md_path = ROOT / (vol.get("raw_script_path") or f"docs/astro-botanica/volumes/vol-{vnum:02d}-{acc.lower()}.md")
    md_text = raw_md_path.read_text(encoding="utf-8") if raw_md_path.exists() else ""
    beats = extract_script_beats(md_text)

    # Pick verified visual plates (always valid relative paths!)
    cover_path = (vol.get("cover") or {}).get("path") or f"assets/astro_botanica/covers/vol-{vnum:02d}.webp"
    acts = vol.get("acts") or []
    def act_plate(idx: int) -> str:
        if idx < len(acts):
            art = acts[idx].get("art") or {}
            if art.get("has_raster") and art.get("path") and (ROOT / art["path"]).exists():
                return art["path"]
        return cover_path

    p_act1 = act_plate(0)
    p_act2 = act_plate(1)
    p_act3 = act_plate(2)

    open_fx, climax_fx = pick_world_hero_fx(world, domain)
    cast_cards = clean_cast_cards(vol)
    metrics_rows = clean_metrics_rows(vol, beats["debrief"])

    # Citation string
    pubs = vol.get("verified_publications") or []
    if pubs:
        p0 = pubs[0]
        auth_lead = clean_ascii_hud((p0.get("authors") or "").split(",")[0], 28)
        cite_short = clean_ascii_hud(f"{auth_lead} et al. · {p0.get('title') or acc}", 78)
        cite_full = clean_ascii_hud(vol.get("publication") or cite_short, 108)
    else:
        cite_short = clean_ascii_hud(f"NASA OSDR {acc} · {vol.get('official_title') or title}", 78)
        cite_full = clean_ascii_hud(vol.get("publication") or cite_short, 108)

    # Build rich, natural spoken narration for all 6 scenes
    # Scene 1: Opening & Title
    s1_nar_parts = beats["narrations"][1][:2]
    if s1_nar_parts:
        s1_nar = take_sentences(" ".join(s1_nar_parts), max_words=32)
    else:
        s1_nar = take_sentences(
            f"Volume {vnum}: {title}. Inside {hardware}, NASA Open Science study {acc} follows {organism} into {world}, asking how living plants rewrite their biology far from Earth.",
            max_words=34,
        )

    # Scene 2: Hardware & Experimental Setup
    off_desc = clean_speech(vol.get("official_description") or "")
    s2_fallback = (
        f"In NASA study {acc}, scientists grew {organism} using {hardware}"
        + (f" across {vol['sample_count']} biological samples" if vol.get("sample_count") else "")
        + f", comparing flight treatments directly against matched terrestrial controls."
    )
    s2_nar = take_sentences(off_desc, max_words=34) if len(off_desc) > 60 else take_sentences(s2_fallback, max_words=34)

    # Scene 3: Molecular Cast Awakening + Optional Authentic Script Cameo
    cast_names = [c["symbol"] for c in cast_cards[:3] if len(c["symbol"]) <= 16]
    cast_phrase = ", ".join(cast_names) if cast_names else "key stress and signaling pathways"
    act2_nar = beats["narrations"][2]
    if act2_nar:
        s3_nar = take_sentences(act2_nar[0], max_words=28)
    else:
        s3_nar = take_sentences(
            f"Beneath the surface, the genome shifts into action. Molecular actors including {cast_phrase} coordinate how {organism} adapts to {domain.lower()}.",
            max_words=30,
        )

    s3_dialogue = [{"speaker": "narrator", "style": "warm, vivid storytelling", "text": s3_nar}]
    cameo_pool = beats["dialogues"][2] or beats["dialogues"][1]
    if cameo_pool:
        sp_label, sp_line = cameo_pool[0]
        v_key, v_style = pick_cameo_voice(sp_label, world)
        s3_dialogue.append({"speaker": v_key, "speaker_label": sp_label, "style": v_style, "text": take_sentences(sp_line, max_words=18)})

    # Scene 4: Cellular Mechanism & Battle
    if len(act2_nar) >= 2:
        s4_nar = take_sentences(" ".join(act2_nar[1:3]), max_words=34)
    elif beats["debrief"]:
        s4_nar = take_sentences(beats["debrief"][0], max_words=34)
    else:
        s4_nar = take_sentences(
            f"Across cellular membranes and genetic relays, {organism} remodels its architecture in real time—revealing how {domain.lower()} governs survival beyond one-G.",
            max_words=32,
        )

    # Scene 5: Quantitative Evidence & OSDR Ledger
    if len(beats["debrief"]) >= 2:
        s5_nar = take_sentences(beats["debrief"][1], max_words=34)
    elif len(act2_nar) >= 3:
        s5_nar = take_sentences(act2_nar[-1], max_words=32)
    else:
        assays_str = ", ".join((vol.get("assays") or ["transcriptomics"])[:2])
        s5_nar = take_sentences(
            f"Using {assays_str}"
            + (f" across {vol['sample_count']} archived samples" if vol.get("sample_count") else "")
            + f", the NASA GeneLab dataset {acc} locks in repeatable, statistically verified evidence of plant spaceflight remodeling.",
            max_words=32,
        )

    # Scene 6: Act III Harvest, Verification & Sunrise Coda
    act3_nar = beats["narrations"][3]
    if act3_nar:
        s6_nar = take_sentences(" ".join(act3_nar[:2]), max_words=34)
    elif len(beats["debrief"]) >= 3:
        s6_nar = take_sentences(beats["debrief"][2], max_words=34)
    else:
        s6_nar = take_sentences(
            f"Preserved, sequenced, and shared openly through NASA OSDR {acc}, these discoveries guide the design of resilient bioregenerative farms for the Moon and Mars.",
            max_words=32,
        )

    next_hook = (
        f"Next: Vol. {next_vol['volume']:02d} ({next_vol['accession']} — {clean_ascii_hud(next_vol['title'], 38)})"
        if next_vol
        else "Explore all 90 NASA OSDR Volumes in the AstroBotanical Catalogue"
    )

    sfx1 = (beats["sfx"][1] or ["ゴゴゴ"])[0]
    sfx2 = (beats["sfx"][2] or ["ドクン"])[0]
    sfx3 = (beats["sfx"][3] or ["シーン..."])[0]

    # Build clean 6-scene structure
    scenes = [
        {
            "id": "s01_title_approach",
            "act": 1,
            "act_label": "Act I · Mission & Awakening",
            "backend": "local_25d",
            "local_plate": p_act1,
            "plate_crop": [0.0, 0.0, 1.0, 1.0],
            "hero_fx": open_fx,
            "camera": {"zoom_start": 1.0, "zoom_end": 1.12, "pan_x": 0.03, "pan_y": -0.01},
            "target_duration": 14,
            "sfx_stamp": sfx1,
            "hud_tag": clean_ascii_hud(f"NASA OSDR: {acc} · {world.upper()} · {domain.upper()}", 68),
            "title_overlay": {
                "kicker": clean_ascii_hud(f"ASTRO-BOTANICA · VOL. {vnum:02d} OF 90 · NASA OSDR {acc}", 64),
                "main": title.upper(),
                "sub": clean_ascii_hud(f"{organism} · {hardware}", 74),
            },
            "dialogue": [{"speaker": "narrator", "style": "warm, poetic, hushed wonder", "text": s1_nar}],
            "subtitle_note": clean_ascii_hud(f"{acc} · {world} · {hardware}", 76),
        },
        {
            "id": "s02_hardware_experiment",
            "act": 1,
            "act_label": "Act I · Mission & Awakening",
            "backend": "local_25d",
            "local_plate": p_act1,
            "plate_crop": [0.04, 0.04, 0.96, 0.96],
            "viz_mode": "mission_architecture",
            "viz_data": {
                "accession": acc,
                "world": world,
                "organism": organism,
                "hardware": hardware,
                "domain": clean_ascii_hud(domain, 34),
                "sample_count": int(vol.get("sample_count") or 0),
                "factors": [clean_ascii_hud(f, 34) for f in (vol.get("factors") or ["Spaceflight vs Ground Control"])[:3]],
                "assays": [clean_ascii_hud(a, 38) for a in (vol.get("assays") or ["Transcriptomics / Phenotyping"])[:2]],
                "mission": clean_ascii_hud(vol.get("mission_name") or vol.get("flight_program") or world, 42),
            },
            "camera": {"zoom_start": 1.02, "zoom_end": 1.11, "pan_x": -0.025, "pan_y": 0.01},
            "target_duration": 15,
            "sfx_stamp": "",
            "hud_tag": clean_ascii_hud(f"EXPERIMENTAL ARCHITECTURE · {hardware} · n={vol.get('sample_count') or 'OSDR'}", 68),
            "dialogue": [{"speaker": "narrator", "style": "warm, clear scientific storytelling", "text": s2_nar}],
            "subtitle_note": clean_ascii_hud(f"Organism: {organism} | Hardware: {hardware}", 76),
        },
        {
            "id": "s03_molecular_cast",
            "act": 2,
            "act_label": "Act II · Molecular Remodeling",
            "backend": "local_25d",
            "local_plate": p_act2,
            "plate_crop": [0.0, 0.0, 1.0, 1.0],
            "viz_mode": "molecular_cast_board",
            "viz_data": {
                "accession": acc,
                "domain": clean_ascii_hud(domain, 36),
                "cast": cast_cards,
            },
            "camera": {"zoom_start": 1.0, "zoom_end": 1.10, "pan_x": 0.02, "pan_y": 0.01},
            "target_duration": 16,
            "sfx_stamp": sfx2,
            "hud_tag": clean_ascii_hud(f"ACT II · MOLECULAR CAST & STUDY ACTORS ({acc})", 68),
            "dialogue": s3_dialogue,
            "subtitle_note": clean_ascii_hud(f"Key Actors: {', '.join(c['symbol'] for c in cast_cards[:4])}", 76),
        },
        {
            "id": "s04_cellular_mechanism",
            "act": 2,
            "act_label": "Act II · Molecular Remodeling",
            "backend": "local_25d",
            "local_plate": p_act2,
            "plate_crop": [0.06, 0.08, 0.94, 0.94],
            "hero_fx": climax_fx,
            "viz_mode": "mechanism_spotlight",
            "viz_data": {
                "domain": clean_ascii_hud(domain, 36),
                "nodes": [
                    {
                        "title": f"{c['symbol']} ({'UP' if c['direction']=='up' else 'DOWN' if c['direction']=='down' else 'KEY'})",
                        "sub": clean_ascii_hud(c["role"], 30),
                        "dir": c["direction"],
                    }
                    for c in cast_cards[:4]
                ],
            },
            "camera": {"zoom_start": 1.02, "zoom_end": 1.15, "pan_x": -0.03, "pan_y": -0.01},
            "target_duration": 16,
            "sfx_stamp": "",
            "hud_tag": clean_ascii_hud(f"CELLULAR MECHANISM · {domain.upper()} · {organism}", 68),
            "dialogue": [{"speaker": "narrator", "style": "stirring, vivid, clear energy", "text": s4_nar}],
            "subtitle_note": clean_ascii_hud(f"Pathway Focus: {domain} ({acc})", 76),
        },
        {
            "id": "s05_osdr_ledger",
            "act": 2,
            "act_label": "Act II · Molecular Remodeling",
            "backend": "local_25d",
            "local_plate": cover_path,
            "plate_crop": [0.0, 0.14, 1.0, 0.78],
            "viz_mode": "metrics_ledger",
            "viz_data": {
                "accession": acc,
                "title": clean_ascii_hud(vol.get("official_title") or title, 70),
                "sample_count": int(vol.get("sample_count") or 0),
                "verified": vol.get("osdr_verified") == "live",
                "rows": metrics_rows,
            },
            "camera": {"zoom_start": 1.0, "zoom_end": 1.08, "pan_x": 0.015, "pan_y": 0.0},
            "target_duration": 15,
            "sfx_stamp": "",
            "hud_tag": clean_ascii_hud(f"VERIFIED NASA OSDR LEDGER · {acc} · {vol.get('study_doi') or 'OPEN SCIENCE'}", 68),
            "dialogue": [{"speaker": "narrator", "style": "steady, confident scientific authority", "text": s5_nar}],
            "subtitle_note": clean_ascii_hud(f"NASA OSDR {acc} · Verified Open Science Record", 76),
        },
        {
            "id": "s06_verification_coda",
            "act": 3,
            "act_label": "Act III · Verification & Future Farms",
            "backend": "local_25d",
            "local_plate": p_act3,
            "plate_crop": [0.0, 0.0, 1.0, 1.0],
            "hero_fx": "cupola_sunrise_coda",
            "camera": {"zoom_start": 1.0, "zoom_end": 1.11, "pan_x": 0.02, "pan_y": -0.015},
            "target_duration": 16,
            "sfx_stamp": sfx3,
            "hud_tag": clean_ascii_hud(f"ACT III · NASA OSDR {acc} · BIOREGENERATIVE LIFE SUPPORT", 68),
            "end_card": {
                "kicker": clean_ascii_hud(f"END OF VOL. {vnum:02d} · NASA OSDR {acc} ({world})", 64),
                "main": title.upper(),
                "citation": clean_ascii_hud(cite_full, 96),
            },
            "dialogue": [{"speaker": "narrator", "style": "deeply warm, hopeful, lingering Ghibli finale", "text": s6_nar}],
            "subtitle_note": next_hook,
        },
    ]

    return {
        "volume": vnum,
        "slug": slug,
        "accession": acc,
        "world": world,
        "study_domain": domain,
        "title": title,
        "subtitle": clean_ascii_hud(f"NASA OSDR {acc} · {organism} · {domain}", 84),
        "citation": cite_full,
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "output_video": f"assets/astro_botanica/videos/{slug}.mp4",
        "output_poster": f"assets/astro_botanica/videos/{slug}-poster.webp",
        "output_vtt": f"assets/astro_botanica/videos/{slug}.vtt",
        "voices": {
            "narrator": {"voice": "Sulafat", "default_style": "warm, poetic, documentary storyteller with gentle awe"},
            "astronaut": {"voice": "Kore", "default_style": "calm, crisp mission specialist"},
            "seedling": {"voice": "Aoede", "default_style": "delicate, curious, crystalline wonder"},
            "root_cmd": {"voice": "Charon", "default_style": "quiet, resolute, steady commander"},
        },
        "scenes": scenes,
    }


def parse_vol_range(spec: str) -> list[int]:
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
    return sorted(v for v in out if 1 <= v <= 90)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vols", default="2-35", help="Volume range/list, e.g. 2-15 or 2-35 or 1-90")
    ap.add_argument("--force", action="store_true", help="Overwrite existing episode JSONs (including Vol. 01 if selected)")
    args = ap.parse_args()

    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    vols_by_num = {int(v["volume"]): v for v in data["volumes"]}
    target_vols = parse_vol_range(args.vols)

    EPISODES_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    skipped = 0
    for vn in target_vols:
        v = vols_by_num[vn]
        acc = v["accession"]
        slug = f"vol-{vn:02d}-{acc.lower().replace('_', '-')}"
        out_path = EPISODES_DIR / f"{slug}.json"
        if out_path.exists() and not args.force:
            skipped += 1
            continue
        ep = compile_volume_episode(v, vols_by_num.get(vn + 1))
        out_path.write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1

    print(f"Compiled {written} episode specs ({skipped} preserved) in {EPISODES_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
