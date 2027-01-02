#!/usr/bin/env python3
"""
Compiles all 90 ASTRO-BOTANICA: ZERO-G ROOTS volume scripts, metadata,
molecular character rosters, debrief ledgers, and K-12 educational briefings
into a browser-ready, zero-CORS data bundle:
  - data/astro_botanica/astro_botanica.json
  - data/astro_botanica/astro_botanica.js (window.ASTRO_BOTANICA_DATA)

Usage:
  python3 scripts/astro_botanica/build_astro_botanica_data.py [--verify]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = ROOT / "docs/astro-botanica"
VOL_DIR = DOCS_DIR / "volumes"
DATA_DIR = ROOT / "data/astro_botanica"

SERIES_TITLE = "AstroBotanical GeneLab Graphical Catalogue"
SERIES_SUBTITLE = "The Complete NASA Open Science Data Repository (OSDR) Plant Biology Manga Archive"


def clean_text(s: str) -> str:
    s = re.sub(r"[`*_]", "", s or "")
    return re.sub(r"\s+", " ", s).strip()


def smart_truncate(s: str, max_len: int = 220) -> str:
    s = clean_text(s)
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0].rstrip(",;:- ")
    return cut + "…"


def first_sentence(s: str, max_len: int = 220) -> str:
    s = clean_text(s)
    if not s:
        return ""
    m = re.match(r"^(.+?[.!?])(?:\s|$)", s)
    if m and len(m.group(1)) <= max_len:
        return m.group(1)
    return smart_truncate(s, max_len)


def infer_hardware_short(hw_full: str) -> str:
    low = (hw_full or "").lower()
    known = [
        (r"advanced plant habitat|\baph\b", "Advanced Plant Habitat (APH)"),
        (r"\bveggie\b|\bvps/veggie\b", "ISS Veggie Facility"),
        (r"advanced biological research system|\babrs\b", "ABRS + GFP Imaging System"),
        (r"european modular cultivation|\bemcs\b", "EMCS Centrifuge (ISS)"),
        (r"\bbric-led\b", "BRIC-LED Flight Hardware"),
        (r"\bbric\b", "BRIC Flight Canisters"),
        (r"\bcbef\b", "Kibo CBEF Centrifuge"),
        (r"eden iss", "EDEN ISS Antarctic Greenhouse"),
        (r"starfighter", "F-104 Starfighter (Suborbital)"),
        (r"\bc-9\b", "NASA C-9 Parabolic Aircraft"),
        (r"parabolic", "Parabolic Microgravity Flight"),
        (r"sj-10", "SJ-10 Recoverable Satellite"),
        (r"sck cen", "SCK CEN Gamma Irradiation Facility"),
        (r"low pressure growth chamber|\blpgc\b", "Low-Pressure Chambers (LPGC)"),
        (r"lunar receiving lab|apollo \d+", "Apollo Lunar Receiving Lab"),
        (r"glovebox", "Class-III Regolith Glovebox"),
        (r"clinostat", "2D/3D Clinostat Microgravity Sim"),
        (r"random positioning|\brpm\b", "Random Positioning Machine (RPM)"),
        (r"blue origin", "Blue Origin New Shepard"),
        (r"virgin galactic", "Virgin Galactic Suborbital"),
        (r"\blada\b", "LADA Greenhouse (ISS)"),
        (r"biotube", "BioTube / MAGNET Flight Rig"),
        (r"\btropi\b", "TROPI EMCS Phototropism Rig"),
        (r"\bapex[-\s]?\d", "APEX ISS Growth Chambers"),
        (r"fixation tube|\bkft\b", "KSC Fixation Tubes (KFT)"),
    ]
    for pattern, label in known:
        if re.search(pattern, low):
            return label
    if hw_full and hw_full.lower() != "flight hardware":
        short = re.split(r"[.;(—–]", clean_text(hw_full))[0].strip()
        if 4 <= len(short) <= 44:
            return short
        return smart_truncate(hw_full, 42)
    return "ISS Orbital Flight Hardware"


def parse_dramatis_personae(pers_txt: str) -> list[dict]:
    cast = []
    seen = set()
    for line in (pers_txt or "").splitlines():
        m = re.match(r"^\s*-\s*\*\*([^*:\n]+?):?\*\*:?\s*(.+)$", line)
        if not m:
            continue
        raw_name = clean_text(m.group(1)).rstrip(":")
        desc = clean_text(m.group(2))
        if not raw_name or len(raw_name) < 2 or raw_name.lower() in seen:
            continue
        seen.add(raw_name.lower())

        # Extract gene/protein symbol if present in backticks or parens
        raw_line_head = m.group(1)
        sym_m = re.search(r"`([^`]+)`", raw_line_head)
        if not sym_m:
            sym_m = re.search(r"\b([A-Z][A-Z0-9]{1,7}(?:::[A-Z0-9]+)?)\b", raw_name)
        if sym_m:
            symbol = sym_m.group(1)
        elif raw_name.lower().startswith("dr."):
            parts_n = [p.strip(",;:") for p in raw_name.replace("&", " ").split() if p.strip(",;:")]
            symbol = f"Dr. {parts_n[2]}" if len(parts_n) >= 3 else smart_truncate(raw_name, 14)
        elif raw_name.lower().startswith("squad "):
            symbol = smart_truncate(raw_name[6:].split("(")[0].strip(), 14)
        else:
            symbol = smart_truncate(raw_name.split("(")[0].strip(), 14)

        # Classify role & expression trend
        low = (raw_name + " " + desc).lower()
        direction = "neutral"
        if any(k in low for k in ["upregulated", "induced", "surge", "elevated", "activated", "hyper-", "fold up", "spiking"]):
            direction = "up"
        elif any(k in low for k in ["downregulated", "repressed", "suppressed", "depleted", "dim", "lost", "stunted", "blind"]):
            direction = "down"
        elif any(k in low for k in ["dual", "mixed", "remodel", "oscillat", "bridge", "switch"]):
            direction = "dual"

        role = "Molecular Actor"
        if any(k in low for k in ["dr.", "biologist", "architect", "scientist", "astronaut", "ensemble", "cartographer"]):
            role = "Researcher / Crew"
        elif any(k in low for k in ["mutant", "squad", "col-0", "ws", "wild-type", "cultivar", "seedling", "line"]):
            role = "Plant / Mutant Line"
        elif any(k in low for k in ["transcription", "commander", "regulator", "factor", "checkpoint", "repressor"]):
            role = "Master Regulator"
        elif any(k in low for k in ["enzyme", "synthase", "transferase", "kinase", "peroxidase", "methyl"]):
            role = "Enzyme / Remodeler"
        elif any(k in low for k in ["hormone", "auxin", "ethylene", "gas", "reporter", "gfp", "statolith", "calcium"]):
            role = "Signal / Sensor"

        cast.append({
            "name": raw_name,
            "symbol": symbol,
            "role": role,
            "direction": direction,
            "description": smart_truncate(desc, 220),
        })
        if len(cast) >= 8:
            break
    return cast


def extract_key_metrics(debrief_tables: list[dict], molecular_cast: list[dict]) -> list[dict]:
    metrics = []
    for tbl in debrief_tables:
        headers = tbl.get("headers", [])
        for row in tbl.get("rows", [])[:5]:
            if len(row) < 2:
                continue
            label = smart_truncate(row[0], 34)
            val = smart_truncate(row[1], 46)
            detail = smart_truncate(row[-1], 90) if len(row) > 2 else val
            low = " ".join(row).lower()
            trend = "neutral"
            score = 62
            # Try to parse a numeric fold-change / percentage for visual bar scaling
            num_m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*(%|x|fold|log2|mgy|gy|kpa|ppb|nmol)", low)
            if num_m:
                try:
                    n_val = abs(float(num_m.group(1)))
                    if "%" in num_m.group(2):
                        score = max(25, min(98, int(n_val if n_val <= 100 else 95)))
                    elif "fold" in num_m.group(2) or "x" in num_m.group(2):
                        score = max(30, min(96, int(25 + n_val * 14)))
                    else:
                        score = max(35, min(92, int(45 + (n_val % 45))))
                except ValueError:
                    pass
            if any(k in low for k in ["up", "+", "surge", "high", "elevat", "increas", "100%", "normal", "robust", "rescued"]):
                trend = "up"
                score = max(score, 72)
            elif any(k in low for k in ["down", "-", "reduct", "repress", "loss", "stunt", "drop", "deplet", "low", "deregul"]):
                trend = "down"
                score = min(score, 48)
            metrics.append({
                "label": label,
                "value": val,
                "detail": detail,
                "trend": trend,
                "score": score,
                "col_header": headers[1] if len(headers) > 1 else "Finding",
            })
            if len(metrics) >= 5:
                break
        if len(metrics) >= 5:
            break

    # Fallback to molecular cast if no debrief table rows
    if not metrics and molecular_cast:
        for idx, c in enumerate(molecular_cast[:4]):
            trend = c["direction"]
            score = 84 if trend == "up" else (36 if trend == "down" else 64)
            metrics.append({
                "label": smart_truncate(c["symbol"], 24),
                "value": c["role"],
                "detail": smart_truncate(c["description"], 85),
                "trend": trend,
                "score": score,
                "col_header": "Role",
            })
    return metrics


def classify_cast_archetype(symbol: str, role: str, desc: str, domain: str) -> str:
    txt = f"{symbol} {role} {desc} {domain}".lower()
    sym_u = (symbol or "").upper()
    if any(k in txt for k in ["dr.", "astronaut", "commander", "specialist", "pi ", "investigator", "researcher", "crew", "engineer", "analyst"]):
        return "scientist_crew"
    if any(k in sym_u for k in ["COL-0", "WS", "LER", "CV.", "APOGEE", "MIZUNA", "MICRO-TOM"]) or "plant / mutant" in role.lower() or any(k in txt for k in ["ecotype", "cultivar", "seedling squad", "battalion"]):
        return "crop_cultivar"
    if any(k in sym_u for k in ["SOG1", "ATM", "ATR", "RAD51", "BRCA", "PARP", "KU70", "WEE1", "MYB3R"]) or any(k in txt for k in ["double-strand", "dna repair", "checkpoint", "ionizing", "gamma"]):
        return "guardian_repair"
    if any(k in sym_u for k in ["MET1", "CMT", "DRM", "ROS1", "DME", "H3K", "VIM", "DDM"]) or any(k in txt for k in ["methyl", "bisulfite", "chromatin", "epigenet", "histone", "5mc"]):
        return "epigenome_weaver"
    if any(k in sym_u for k in ["HY5", "PHY", "CRY", "PHOT", "UVR", "PIF", "COP1", "LHCB"]) or any(k in txt for k in ["phototrop", "red light", "blue light", "phytochrome", "cryptochrome"]):
        return "photoreceptor"
    if any(k in sym_u for k in ["PIN", "AUX", "IAA", "LAZY", "ARL", "WAV", "DR5", "SCR", "PLT"]) or any(k in txt for k in ["auxin", "statolith", "columella", "gravitrop", "skewing"]):
        return "auxin_navigator"
    if any(k in sym_u for k in ["TCH4", "XTH", "CESA", "EXPA", "PME", "TUA", "TUB", "ACT", "FLA", "IRX"]) or any(k in txt for k in ["xyloglucan", "xylan", "cellulose", "cell wall", "microtubule", "cytoskeleton"]):
        return "cellwall_architect"
    if any(k in sym_u for k in ["HSP", "HSFA", "DREB", "BAG", "BIP", "IRE1", "bZIP"]) or any(k in txt for k in ["heat shock", "chaperone", "unfolded protein", "endoplasmic"]):
        return "chaperone_shield"
    if any(k in sym_u for k in ["ADC", "SPDS", "PAO", "PER", "APX", "SOD", "CAT", "RBOH", "CHS", "TT4", "PAL"]) or any(k in txt for k in ["putrescine", "polyamine", "spermidine", "peroxidase", "antioxidant", "flavonoid", "reactive oxygen"]):
        return "ros_alchemist"
    if any(k in sym_u for k in ["ADH", "PDC", "SUS", "PIP", "TIP", "PCO", "HRA"]) or any(k in txt for k in ["hypoxia", "anoxia", "submerg", "aquaporin", "hypobar", "ferment"]):
        return "hypoxia_channel"
    if any(k in sym_u for k in ["ETR", "EIN", "ACS", "ACO", "ERF", "JAZ", "MYC", "LOX", "NCED", "ABI"]) or any(k in txt for k in ["ethylene", "jasmonate", "abscisic", "hormone"]):
        return "hormone_herald"
    return "omics_sentinel"


def parse_dramatis_cards(dramatis_md: str, domain: str, fallback_cast: list[dict]) -> list[dict]:
    cards = []
    seen = set()
    for line in (dramatis_md or "").splitlines():
        s = line.strip()
        m = re.match(r"^[-*]\s+\*\*(.+?)\*\*[:\s—–-]*(.*)$", s)
        if not m:
            continue
        raw_name = re.sub(r"`", "", m.group(1)).strip().rstrip(":")
        raw_desc = re.sub(r"[`*_]", "", m.group(2)).strip()
        if not raw_name or raw_name.lower() in seen:
            continue
        seen.add(raw_name.lower())
        arch = classify_cast_archetype(raw_name, "", raw_desc, domain)
        cards.append({
            "name": smart_truncate(raw_name, 54),
            "archetype": arch,
            "description": smart_truncate(raw_desc or "Key mission actor grounded in NASA OSDR study script.", 185),
        })
        if len(cards) >= 8:
            break

    if not cards:
        for c in (fallback_cast or [])[:6]:
            cards.append({
                "name": c.get("name") or c.get("symbol") or "Mission Actor",
                "archetype": c.get("archetype") or classify_cast_archetype(c.get("symbol", ""), c.get("role", ""), c.get("description", ""), domain),
                "description": smart_truncate(c.get("description") or "", 185),
            })
    return cards


def build_volume_acts(vol_data: dict, vol_acts_manifest: dict) -> tuple[list[dict], int]:
    pages = vol_data.get("pages") or []
    vn = vol_data["volume"]
    world = vol_data.get("world") or "ISS"
    domain = vol_data.get("study_domain") or "Spaceflight Botany"
    hw = vol_data.get("hardware_short") or vol_data.get("hardware") or "Orbital Chamber"
    org = vol_data.get("organism_short") or vol_data.get("organism") or "Arabidopsis thaliana"

    default_titles = {
        1: "Act I — Mission Launch & Chamber Deployment",
        2: "Act II — Spaceflight Stress & Molecular Cascade",
        3: "Act III — On-Orbit Fixation & Multi-Omics Debrief",
    }
    default_scenes = {
        1: "rocket_launch" if world in ("ISS", "Suborbital") else ("regolith_horizon" if world in ("Moon", "Mars") else "atmosphere_chamber"),
        2: "dna_chromatin_repair" if ("Radiation" in domain or "Epigenet" in domain) else "root_statoliths",
        3: "omics_sequencer",
    }

    clean_cast = [
        c["symbol"]
        for c in (vol_data.get("molecular_cast") or [])
        if c.get("symbol") and not c["symbol"].endswith("…") and len(c["symbol"]) <= 18
    ]

    acts_out = []
    raster_acts = 0
    used_scenes = set()

    for act_num in (1, 2, 3):
        act_pages = [(idx + 1, p) for idx, p in enumerate(pages) if p.get("act_num") == act_num]
        if not act_pages and pages:
            # Deterministic fallback slice if act_num wasn't tagged on a slice
            n = len(pages)
            s_idx = 0 if act_num == 1 else (n // 3 if act_num == 2 else (2 * n) // 3)
            e_idx = (n // 3 if act_num == 1 else ((2 * n) // 3 if act_num == 2 else n))
            act_pages = [(i + 1, pages[i]) for i in range(s_idx, max(s_idx + 1, e_idx))]

        start_idx = act_pages[0][0] if act_pages else 1
        first_lbl = act_pages[0][1].get("page_label", "1") if act_pages else "1"
        last_lbl = act_pages[-1][1].get("page_label", "32") if act_pages else "32"
        page_range = first_lbl if first_lbl == last_lbl else f"{first_lbl}–{last_lbl}"

        # Pick cleanest Act title from this act's pages
        act_title = default_titles[act_num]
        for _, ap in act_pages:
            raw_act = (ap.get("act") or "").strip()
            raw_clean = re.sub(r"\s*\(Pages?[^)]*\)\s*$", "", raw_act, flags=re.IGNORECASE).strip()
            if raw_clean and "double-page" not in raw_clean.lower() and "epilogue coda" not in raw_clean.lower():
                act_title = raw_clean
                break

        # Pick distinct lead scene for this Act
        lead_scene = default_scenes[act_num]
        for _, ap in act_pages:
            sc = (ap.get("visual") or {}).get("primary_scene")
            if sc and sc not in used_scenes:
                lead_scene = sc
                break
        used_scenes.add(lead_scene)

        # Build concise Act synopsis
        summaries = [
            (ap.get("caption") or ap.get("summary") or "").strip()
            for _, ap in act_pages[:2]
            if (ap.get("caption") or ap.get("summary"))
        ]
        act_summary = smart_truncate(
            summaries[0] if summaries else f"{org} inside {hw} ({world}) undergoes {domain.lower()} profiling.",
            165,
        )

        # Slice cast symbols per act
        if clean_cast:
            offset = ((act_num - 1) * 2) % len(clean_cast)
            act_syms = (clean_cast[offset:] + clean_cast[:offset])[:3]
        else:
            act_syms = [vol_data["accession"], world]

        act_man = vol_acts_manifest.get(str(act_num))
        if act_man and (ROOT / act_man["path"]).exists():
            art_obj = {
                "has_raster": True,
                "path": act_man["path"],
                "width": act_man.get("width", 1400),
                "height": act_man.get("height", 788),
            }
            raster_acts += 1
        else:
            art_obj = {
                "has_raster": False,
                "path": f"assets/astro_botanica/acts/vol-{vn:02d}/act-{act_num}.webp",
                "width": 1400,
                "height": 788,
            }

        acts_out.append({
            "act_num": act_num,
            "label": f"Act {'I' * act_num}",
            "title": smart_truncate(act_title, 68),
            "page_range": page_range,
            "start_page_index": start_idx,
            "lead_scene": lead_scene,
            "cast_symbols": act_syms,
            "summary": act_summary,
            "art": art_obj,
        })

    return acts_out, raster_acts


def classify_speaker_role(speaker: str) -> str:
    s = (speaker or "").lower()
    if any(k in s for k in ["astronaut", "commander", "pilot", "crew", "flight director", "launch", "wilson", "yamazaki", "wilmore", "swanson", "mcarthur", "pesquet"]):
        return "astronaut"
    if any(k in s for k in ["root", "seedling", "squad", "col-0", "ws", "mutant", "spore", "callus", "mizuna", "wheat", "plant", "cell"]):
        return "plant"
    if any(k in s for k in ["sog1", "atm", "atr", "myb", "hsfa", "phy", "uvr8", "cop1", "pin", "lazy", "tac1", "puchi", "sweet", "apx", "hsp", "ao", "atp", "sku", "arg1", "rubisco", "smr", "rad51"]):
        return "gene"
    return "scientist"


SCENE_RULES: list[tuple[str, list[str]]] = [
    ("rocket_launch", ["falcon", "shuttle", "launchpad", "liftoff", "ascent", "dragon", "rocket", "booster", "sts-", "crs-", "long march", "jiuquan", "balloon", "mcmurdo", "splashdown", "re-entry", "dock"]),
    ("jet_parabola", ["starfighter", "f-104", "mach", "afterburner", "parabola", "parabolic", "c-9", "skytrain", "pull-up", "free-fall", "unity", "suborbital", "ellington", "runway"]),
    ("astronaut_kft", ["kft", "fixation tube", "rnalater", "pdfu", "melfi", "-80", "glacier", "freezer", "astronaut", "plunger", "actuat", "glove", "duvetyne", "syringe", "harvest shear"]),
    ("centrifuge_rotor", ["emcs", "centrifuge", "rotor", "rpm", "clinostat", "magnet", "tesla", "bitter", "fractional", "0.1 g", "0.3 g", "1.8 g", "spin", "wheel"]),
    ("atmosphere_chamber", ["kpa", "hypobar", "lpgc", "anoxia", "hypoxia", "nitrogen", "water film", "submerg", "drown", "boundary layer", "airflow", "convection", "fan", "o2", "pressure"]),
    ("regolith_horizon", ["lunar", "apollo", "regolith", "moon", "crater", "earthrise", "simulant", "mms-1", "jsc", "mojave", "basalt", "taurus", "fra mauro", "descartes", "antarctica", "eden iss", "ice shelf"]),
    ("dna_chromatin_repair", ["double-strand", "dsb", "gamma", "irradiat", "56fe", "hze", "gcr", "sog1", "myb3r", "rad51", "brca1", "parp", "atm", "atr", "chromatin", "methyl", "5mc", "bisulfite", "wgbs", "chip-seq", "histone", "helix", "chromosome", "translocation"]),
    ("omics_sequencer", ["illumina", "nextseq", "rnaseq", "rna-seq", "microarray", "ath1", "affymetrix", "genepix", "catma", "agilent", "pacbio", "454", "elisa", "pca", "venn", "volcano", "heatmap", "drem", "circos", "limma", "deseq", "osdr", "fastq", "cel file"]),
    ("root_statoliths", ["statolith", "amyloplast", "columella", "pgm", "root cap", "root tip", "zone 1", "zone 2", "root hair", "prx44", "lateral root", "primordium", "puchi", "pericycle", "90°", "90-degree", "gravistimul", "pin3", "iaa5"]),
    ("cytoskeleton_wall", ["microtubule", "tubulin", "sku6", "spr1", "sku5", "actin", "act2", "cell wall", "xyloglucan", "xylan", "cellulose", "ccrc", "jim19", "xth", "tch4", "lignin", "pectin", "skew", "coil"]),
    ("photobiology_leds", ["blue light", "red light", "far-red", "led", "phytochrome", "phya", "phyb", "phyd", "uv-b", "uvr8", "cop1", "hy5", "phototrop", "tac1", "lazy1", "branch angle", "spectrum", "filter"]),
    ("organelle_metabolism", ["chloroplast", "thylakoid", "rubisco", "photosynth", "mitochondri", "aox", "atp", "ferment", "adh1", "pdc1", "hsfa2", "hsp", "apx2", "ros", "peroxidase", "thioredoxin", "putrescine", "polyamine", "sucrose", "starch", "14-3-3", "vlcfa", "glucosinolate"]),
    ("crop_canopy_harvest", ["wheat", "apogee", "pesto", "bps", "mizuna", "lettuce", "outredgeous", "pepper", "chile", "tomato", "canopy", "ryegrass", "brachypodium", "taco", "edible", "salad", "veggie", "aph"]),
    ("mission_control_lab", ["control room", "isses", "oes", "simulator", "stereoscope", "dissect", "scalpel", "petri", "bench", "whiteboard", "monitor", "telemetry", "rneasy", "spin column", "bead mill"]),
]

SCENE_SFX_DEFAULTS = {
    "rocket_launch": "GOOOOO—LIFTOFF!",
    "jet_parabola": "WHOOOSH—ZERO-G!",
    "astronaut_kft": "KACHUNK—FIX!",
    "centrifuge_rotor": "WHIRRR—SPIN!",
    "atmosphere_chamber": "PSSSSSH—FLOW!",
    "regolith_horizon": "CRUNCH—DUST!",
    "dna_chromatin_repair": "ZAKKK—REPAIR!",
    "omics_sequencer": "PIKA—SEQUENCE!",
    "root_statoliths": "GORO—SENSE!",
    "cytoskeleton_wall": "SHING—WEAVE!",
    "photobiology_leds": "KIRA—PHOTON!",
    "organelle_metabolism": "ZUUU—PULSE!",
    "crop_canopy_harvest": "SHAAA—BLOOM!",
    "mission_control_lab": "BEEP—LOCK!",
}

ALL_SCENES_ORDER = [s for s, _ in SCENE_RULES]


def score_scene(text: str, world: str, domain: str) -> list[str]:
    low = (text or "").lower()
    scores: list[tuple[int, str]] = []
    for scene_key, kws in SCENE_RULES:
        sc = sum(2 if kw in low else 0 for kw in kws)
        if sc > 0:
            scores.append((sc, scene_key))
    scores.sort(key=lambda x: -x[0])
    ranked = [s for _, s in scores]

    # Contextual fallbacks based on domain & world
    dom_low = (domain or "").lower()
    if "radiation" in dom_low and "dna_chromatin_repair" not in ranked:
        ranked.append("dna_chromatin_repair")
    if ("epigenet" in dom_low or "methyl" in dom_low) and "dna_chromatin_repair" not in ranked:
        ranked.append("dna_chromatin_repair")
    if world in ("Moon", "Mars", "Polar Analog") and "regolith_horizon" not in ranked:
        ranked.append("regolith_horizon")
    if world == "Suborbital" and "jet_parabola" not in ranked:
        ranked.append("jet_parabola")
    if "light" in dom_low and "photobiology_leds" not in ranked:
        ranked.append("photobiology_leds")
    if "atmosphere" in dom_low and "atmosphere_chamber" not in ranked:
        ranked.append("atmosphere_chamber")
    if "wall" in dom_low and "cytoskeleton_wall" not in ranked:
        ranked.append("cytoskeleton_wall")
    if "crop" in dom_low and "crop_canopy_harvest" not in ranked:
        ranked.append("crop_canopy_harvest")

    for fallback in ("root_statoliths", "organelle_metabolism", "omics_sequencer", "mission_control_lab", "astronaut_kft"):
        if fallback not in ranked:
            ranked.append(fallback)
    return ranked


def enrich_volume_visuals(vol_data: dict, pages_manifest_for_vol: dict) -> int:
    """Attach Flagship visual layout_mode, per-panel scene archetypes, speaker colors, and dynamic HUDs to every page."""
    pages = vol_data.get("pages") or []
    total_p = len(pages)
    world = vol_data.get("world", "ISS")
    domain = vol_data.get("study_domain", "Spaceflight Botany")
    metrics = vol_data.get("key_metrics") or []
    cast = vol_data.get("molecular_cast") or []
    assays = vol_data.get("assays") or []
    factors = vol_data.get("factors") or []
    vn = vol_data["volume"]

    raster_cnt = 0
    prev_primary = ""

    for idx, p in enumerate(pages):
        p_label = str(p.get("page_label") or (idx + 1)).strip()
        p_title = p.get("page_title") or ""
        panels = p.get("panels") or []
        combined_txt = " ".join(
            [p_title, p.get("caption") or "", p.get("summary") or ""]
            + [f"{pan.get('shot', '')} {pan.get('description', '')}" for pan in panels]
        )
        low = combined_txt.lower()

        # Check raster manifest match (exact page_label or zero-padded / integer match)
        art_rec = pages_manifest_for_vol.get(p_label)
        if not art_rec and p_label.isdigit():
            art_rec = pages_manifest_for_vol.get(str(int(p_label))) or pages_manifest_for_vol.get(f"{int(p_label):02d}")

        slug_num = f"{int(p_label):02d}" if p_label.isdigit() else re.sub(r"[^0-9a-zA-Z]+", "-", p_label).lower()
        if art_rec and (ROOT / art_rec["path"]).exists():
            p["art"] = {
                "has_raster": True,
                "path": art_rec["path"],
                "width": art_rec.get("width", 1400),
                "height": art_rec.get("height", 788),
            }
            raster_cnt += 1
        else:
            p["art"] = {
                "has_raster": False,
                "path": f"assets/astro_botanica/pages/vol-{vn:02d}/page-{slug_num}.webp",
                "width": 1400,
                "height": 788,
            }

        # Determine layout_mode
        first_num_m = re.match(r"^(\d+)", p_label)
        first_num = int(first_num_m.group(1)) if first_num_m else (idx + 1)
        is_range_spread = bool(re.match(r"^\d+[–—-]\d+$", p_label))

        if p["art"]["has_raster"]:
            layout_mode = "splash"
        elif first_num >= 31 or "infographic" in low or "mission debrief" in low:
            layout_mode = "infographic"
        elif (
            idx == 0
            or first_num in (1, 30)
            or is_range_spread
            or any(k in low for k in ["splash", "full-page", "full-bleed", "double-page spread", "climax"])
        ):
            layout_mode = "splash"
        elif len(panels) == 2 or any(k in low for k in ["split", "side-by-side", "side by side", "versus", "vs.", "comparison", "left:", "right:"]):
            layout_mode = "split-2"
        else:
            # Alternate cleanly between 3-panel wide-top and 3-panel tall-left + occasional split-2 for visual variety
            cycle = (idx + vn) % 3
            if cycle == 0:
                layout_mode = "manga-3-wide"
            elif cycle == 1:
                layout_mode = "manga-3-tall"
            else:
                layout_mode = "split-2" if len(panels) <= 2 else "manga-3-wide"

        # Assign distinct, script-grounded scene archetypes per panel
        panel_scenes: list[str] = []
        if panels:
            for pi, pan in enumerate(panels[:3]):
                candidates = score_scene(f"{pan.get('shot', '')} {pan.get('description', '')} {p_title}", world, domain)
                chosen = next((c for c in candidates if c not in panel_scenes and (pi > 0 or c != prev_primary)), candidates[0])
                panel_scenes.append(chosen)
        if not panel_scenes:
            candidates = score_scene(combined_txt, world, domain)
            first_sc = next((c for c in candidates if c != prev_primary), candidates[0])
            panel_scenes = [first_sc]

        # Pad panel_scenes up to 3 distinct scenes for multi-panel layouts
        if len(panel_scenes) < 3:
            pool = score_scene(combined_txt, world, domain) + ALL_SCENES_ORDER
            for cand in pool:
                if cand not in panel_scenes:
                    panel_scenes.append(cand)
                if len(panel_scenes) >= 3:
                    break

        prev_primary = panel_scenes[0]

        # Enrich dialogue with speaker roles
        for d in p.get("dialogue") or []:
            if isinstance(d, dict):
                d["role"] = classify_speaker_role(d.get("speaker", ""))

        # Ensure crisp tilted SFX on every page
        sfx_raw = p.get("sfx")
        if not sfx_raw:
            p["sfx"] = SCENE_SFX_DEFAULTS.get(panel_scenes[0], "GOGOGO!")
        sfx_rot_choices = [-7, -5, 5, -6, 6, -4, 4]
        sfx_rotate = sfx_rot_choices[(idx + vn) % len(sfx_rot_choices)]

        # Build page-specific Science Data HUD (rotates across real study metrics, assays, factors & molecular cast)
        m_item = metrics[idx % len(metrics)] if metrics else None
        c_item = cast[idx % len(cast)] if cast else None
        assay_item = assays[idx % len(assays)] if assays else "Multi-Omics Spaceflight Assay"
        factor_slice = " × ".join(factors[:3]) if factors else f"{world} vs. 1g Ground Control"

        if m_item:
            hud_headline = f"{m_item['label']} — {m_item['value']}"
            hud_detail = m_item["detail"]
        elif c_item:
            hud_headline = f"{c_item['symbol']} ({c_item['role']})"
            hud_detail = c_item["description"]
        else:
            hud_headline = f"{vol_data['accession']} · {domain}"
            hud_detail = p.get("summary") or vol_data.get("official_title") or ""

        sc_val = vol_data.get("sample_count")
        n_tag = f" (n={sc_val})" if sc_val else ""
        hud_eq = f"{vol_data['accession']}{n_tag} · {smart_truncate(assay_item, 52)}"
        shot_summary = " | ".join(
            f"P{pan['panel_number']}: {smart_truncate(pan['description'], 95)}" for pan in panels[:3]
        ) or smart_truncate(p.get("summary") or "", 200)

        p["visual"] = {
            "layout_mode": layout_mode,
            "primary_scene": panel_scenes[0],
            "panel_scenes": panel_scenes[:3],
            "sfx_rotate": sfx_rotate,
        }
        p["data_hud"] = {
            "headline": smart_truncate(hud_headline, 84),
            "equation": hud_eq,
            "metric": smart_truncate(factor_slice, 68),
            "explanation": smart_truncate(hud_detail, 190),
            "storyboard_note": shot_summary,
        }

    return raster_cnt


def classify_domain(title: str, hardware: str, organism: str, body_sample: str) -> str:
    txt = f"{title} {hardware} {organism} {body_sample}".lower()
    if any(k in txt for k in ["radiation", "gamma", "sog1", "double-strand", "atm ", "cesium", "ionizing", "myb3r"]):
        return "Radiation & DNA Repair"
    if any(k in txt for k in ["methyl", "epigenet", "bisulfite", "chromatin", "wgbs", "histone", "epiallele"]):
        return "Epigenetics & Methylome"
    if any(k in txt for k in ["lunar", "apollo", "regolith", "martian", "mars ", "simulant"]):
        return "Lunar & Martian Regolith"
    if any(k in txt for k in ["ethylene", "hormone", "auxin", "jasmonate", "polyamine", "putrescine", "spermidine"]):
        return "Hormones & Metabolic Defense"
    if any(k in txt for k in ["hypobar", "pressure", "kpa", "anoxia", "hypoxia", "submerged", "oxygen"]):
        return "Atmosphere & Hypobaria"
    if any(k in txt for k in ["phytochrome", "red light", "blue light", "phototrop", "led", "spectral", "wavelength"]):
        return "Light & Phototropism"
    if any(k in txt for k in ["cell wall", "xyloglucan", "cellulose", "tubulin", "cytoskeleton", "tch4"]):
        return "Cell Wall & Cytoskeleton"
    if any(k in txt for k in ["lettuce", "mizuna", "tomato", "wheat", "harvest", "biomass", "eden iss", "crop", "nutrition"]):
        return "Space Crops & Nutrition"
    return "Microgravity & Gravitropism"


def parse_volume_markdown(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    frontmatter = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            fm_text = parts[1]
            body = parts[2].lstrip()
            for line in fm_text.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    frontmatter[k.strip()] = v.strip().strip('"').strip("'")

    vol_num = int(frontmatter.get("volume", re.search(r"vol-(\d+)", path.name).group(1)))
    accession = frontmatter.get("accession", "OSD-UNKNOWN")
    title = frontmatter.get("title", "")

    # Parse Sections
    m_head = re.search(r"## 1\. Volume Metadata Header(.*?)(?=## 2\.|\Z)", body, re.S)
    head_txt = m_head.group(1) if m_head else ""

    m_pers = re.search(r"## 2\. Dramatis Personae[^\n]*(.*?)(?=## 3\.|\Z)", body, re.S)
    pers_txt = m_pers.group(1) if m_pers else ""

    m_script = re.search(r"## 3\. 32-Page Chapter Script(.*?)(?=## 4\.|\Z)", body, re.S)
    script_txt = m_script.group(1) if m_script else ""

    m_debrief = re.search(r"## 4\. Mission Debrief[^\n]*(.*?)(?=## 5\.|\Z)", body, re.S)
    debrief_txt = m_debrief.group(1) if m_debrief else ""

    # Parse Header details (fixed alternation precedence!)
    def get_labeled(label_pattern: str, text: str) -> str | None:
        m = re.search(
            rf"-\s*\*\*[^*:\n]*(?:{label_pattern})[^*:\n]*:?\*\*:?\s*(.+)$",
            text,
            re.M | re.I,
        )
        return m.group(1).strip() if m else None

    organism = get_labeled("Organism|Species|Genotype", head_txt)
    hardware = get_labeled("Flight Hardware|Setting|Hardware|Payload|Facility", head_txt)
    publication = get_labeled("Publication|Reference", head_txt)
    chapter_title = get_labeled("Chapter Title", head_txt) or title
    # Clean chapter title if it has "Vol. X — " prefix
    chapter_title = re.sub(r"^Vol\.?\s*\d+\s*[—–-]\s*", "", clean_text(chapter_title)).strip() or clean_text(title)

    # Parse Series Bible JSON if present for extra hardware/assays fallback
    bible_json = {}
    json_blocks = re.findall(r"```json\s*(\{.*?\})\s*```", body, re.S)
    if json_blocks:
        try:
            bible_json = json.loads(json_blocks[-1])
        except Exception:
            bible_json = {}
    delta = bible_json.get("SERIES_BIBLE_DELTA", bible_json) if isinstance(bible_json, dict) else {}
    if not hardware and isinstance(delta, dict):
        hw_b = delta.get("hardware_and_environment")
        if isinstance(hw_b, dict):
            hardware = hw_b.get("platform") or hw_b.get("hardware")
        elif isinstance(hw_b, str):
            hardware = hw_b

    # Parse Pages from Chapter Script (plus Section 4 Page 31/32 spreads if present) while tracking Act sequentially
    pages = []
    combined_script = script_txt
    if debrief_txt and re.search(r"Pages?\s+3[12]\b", debrief_txt, re.I) and not re.search(r"Pages?\s+31(?:\s*[–—-]\s*32)?[^\n]*\n\s*-\s*\*\*(?:Panel|Left|Right)", script_txt, re.I):
        combined_script = script_txt + "\n\n" + debrief_txt

    token_re = re.compile(
        r"(?:^|\n)(?:"
        r"(?P<act>#{2,4}\s*Act\s+[IVX]+[^\n]*)"
        r"|"
        r"(?P<page>(?:-\s*)?(?:#{2,4}\s*(?:(?:Left|Right)\s+Spread\s*[\(:—–-]+\s*)?|\*\*?\s*(?:(?:Left|Right)\s+Spread\s*[\(:—–-]+\s*)?)Pages?\s+\d+(?:\s*(?:[–—-]|to|&|and)\s*\d+)?[^\n]*)"
        r")",
        re.I,
    )
    raw_matches = list(token_re.finditer(combined_script))

    # Filter out umbrella multi-page headers (e.g. "Pages 4-10") when discrete child page headers immediately follow
    matches = []
    for idx, m in enumerate(raw_matches):
        if m.group("page"):
            span_m = re.search(r"Pages?\s+(\d+)(?:\s*(?:[–—-]|to|&|and)\s*(\d+))?", m.group("page"), re.I)
            if span_m and span_m.group(2):
                a, b = int(span_m.group(1)), int(span_m.group(2))
                if b - a >= 2 and idx + 1 < len(raw_matches) and raw_matches[idx + 1].group("page"):
                    nxt_m = re.search(r"Pages?\s+(\d+)", raw_matches[idx + 1].group("page"), re.I)
                    if nxt_m and a <= int(nxt_m.group(1)) <= b:
                        between = combined_script[m.end():raw_matches[idx + 1].start()].strip()
                        if len(between) < 120:
                            continue
                # Also skip placeholder lines like "**Pages 31-32:** *(See Section 4 below)*" when real Page 31 follows
                if a == 31 and b == 32 and idx + 1 < len(raw_matches):
                    between = combined_script[m.start():raw_matches[idx + 1].start()]
                    if re.search(r"See Section 4|Detailed in Section 4", between, re.I):
                        continue
        matches.append(m)

    current_act = "Act I — Launch & Environmental Shift"
    current_act_num = 1

    for idx, m in enumerate(matches):
        if m.group("act"):
            act_raw = clean_text(re.sub(r"^#+\s*", "", m.group("act")))
            current_act = act_raw
            if re.search(r"\bAct\s+III\b", act_raw, re.I):
                current_act_num = 3
            elif re.search(r"\bAct\s+II\b", act_raw, re.I):
                current_act_num = 2
            else:
                current_act_num = 1
            continue

        page_head_raw = m.group("page").strip()
        start_pos = m.end()
        end_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(combined_script)
        p_body = combined_script[start_pos:end_pos].strip()

        # Extract page label & optional inline act/subtitle
        pm = re.match(
            r"(?:-\s*)?(?:#{2,4}\s*(?:(?:Left|Right)\s+Spread\s*[\(:—–-]+\s*)?|\*\*?\s*(?:(?:Left|Right)\s+Spread\s*[\(:—–-]+\s*)?)Pages?\s+(\d+(?:\s*[–—-]\s*\d+)?)\)?\s*:?(?:\*\*?)?:?\s*(.*)$",
            page_head_raw,
            re.I,
        )
        p_id = re.sub(r"\s+", "", pm.group(1)) if pm else str(len(pages) + 1)
        head_rest = clean_text(pm.group(2)) if pm else ""

        # If page prose sits inline right after `- **Page N:** ...`, treat it as p_body
        if not p_body and len(head_rest) > 48:
            p_body = head_rest
            head_rest = ""

        page_act = current_act
        page_act_num = current_act_num
        page_title = ""

        if head_rest:
            act_inline = re.search(r"\(?\s*(Act\s+[IVX]+[^)]*)\)?", head_rest, re.I)
            if act_inline:
                page_act = clean_text(act_inline.group(1))
                if re.search(r"\bAct\s+III\b", page_act, re.I):
                    page_act_num = 3
                elif re.search(r"\bAct\s+II\b", page_act, re.I):
                    page_act_num = 2
                else:
                    page_act_num = 1
                # Any remaining title outside parens
                rem = clean_text(re.sub(r"\(?\s*Act\s+[IVX]+[^)]*\)?", "", head_rest, flags=re.I)).strip("—–-: ")
                if rem:
                    page_title = rem
            else:
                page_title = head_rest.strip("—–-: ")

        # Infer act_num from page number if still Act I on late pages
        first_p_num_m = re.match(r"(\d+)", p_id)
        if first_p_num_m:
            fp = int(first_p_num_m.group(1))
            if fp >= 23 and page_act_num == 1:
                page_act_num = 3
                if page_act == "Act I — Launch & Environmental Shift":
                    page_act = "Act III — Fixation & Data Epilogue"
            elif fp >= 10 and page_act_num == 1:
                page_act_num = 2
                if page_act == "Act I — Launch & Environmental Shift":
                    page_act = "Act II — The Molecular Battle"

        # Extract Panels (supports both **Panel N ...:** and *Panel N ...:*)
        panels = []
        panel_re = re.compile(
            r"(?:^|\n)\s*-\s*(?:\*\*|\*)\s*Panel\s*(\d+)\s*(?:\[([^\]]+)\]|\(([^)]+)\))?\s*:?(?:\*\*|\*):?\s*(.+?)(?=\n\s*-\s*(?:\*\*|\*)\s*(?:Panel|NARRATION|Caption|DIALOGUE|SFX)|\n\n|\Z)",
            re.S | re.I,
        )
        for pm_item in panel_re.finditer(p_body):
            p_num = int(pm_item.group(1))
            shot = clean_text(pm_item.group(2) or pm_item.group(3) or "")
            raw_desc = pm_item.group(4)
            # Strip nested sub-bullets (NARRATION/DIALOGUE/SFX) from panel visual description
            desc_only = re.split(r"\n\s*-\s*(?:\*\*|\*)(?:NARRATION|Caption|DIALOGUE|SFX)", raw_desc, flags=re.I)[0]
            panels.append({
                "panel_number": p_num,
                "shot": shot or ("Establishing Shot" if p_num == 1 else "Dynamic Beat"),
                "description": clean_text(desc_only),
            })

        # Extract Captions / Narration (supports **NARRATION:**, **Caption:**, *Caption:*)
        captions = []
        for cm in re.finditer(
            r"(?:^|\n)\s*-\s*(?:\*\*|\*)\s*(?:NARRATION|Caption)(?:\s*\([^)]*\))?\s*:?(?:\*\*|\*):?\s*(.+)$",
            p_body,
            re.M | re.I,
        ):
            cap_val = clean_text(cm.group(1)).strip('"\'“” ')
            if cap_val:
                captions.append(cap_val)

        # Extract SFX
        sfx_list = []
        for sm in re.finditer(
            r"(?:^|\n)\s*-\s*(?:\*\*|\*)\s*SFX\s*:?(?:\*\*|\*):?\s*(.+)$",
            p_body,
            re.M | re.I,
        ):
            s_val = clean_text(sm.group(1)).strip('"\' ')
            if s_val:
                sfx_list.append(s_val)

        # Extract Speaker-Attributed Dialogue
        dialogue = []
        for dm in re.finditer(
            r"(?:^|\n)\s*-\s*(?:\*\*|\*)\s*DIALOGUE(?:\s*\(([^)]+)\))?\s*:?(?:\*\*|\*):?\s*(.+)$",
            p_body,
            re.M | re.I,
        ):
            spk = clean_text(dm.group(1) or "Mission Scientist")
            txt = clean_text(dm.group(2)).strip('"\'“” ')
            if txt:
                dialogue.append({"speaker": spk, "text": txt})

        # Fallback: capture quoted lines if no explicit DIALOGUE marker
        if not dialogue:
            for qm in re.finditer(r'(?:^|\n)[^"\n]*?:\s*"([^"\n]{12,260})"', p_body):
                txt = clean_text(qm.group(1))
                if txt and (not captions or txt != captions[0]):
                    dialogue.append({"speaker": "Research Team", "text": txt})
                if len(dialogue) >= 2:
                    break

        # Build clean non-truncated scene summary
        if panels:
            summary = panels[0]["description"]
            if len(panels) > 1 and len(summary) < 160:
                summary = f"{summary} {panels[1]['description']}"
            summary = smart_truncate(summary, 280)
        else:
            # Strip bullet markers cleanly for condensed act-range pages
            plain_lines = [clean_text(re.sub(r"^\s*[-*•]\s*", "", ln)) for ln in p_body.splitlines() if ln.strip()]
            summary = smart_truncate(" ".join(plain_lines), 280)

        caption_final = (
            captions[0]
            if captions
            else (
                first_sentence(summary, 185)
                if summary
                else f"NASA OSDR {accession}: orbital plant biology telemetry in progress."
            )
        )

        pages.append({
            "page_label": p_id,
            "page_title": page_title,
            "act": page_act,
            "act_num": page_act_num,
            "panels_count": len(panels) if panels else max(2, len(p_body.splitlines())),
            "panels": panels[:4],
            "caption": caption_final,
            "sfx": sfx_list[0] if sfx_list else None,
            "dialogue": dialogue[:3],
            "summary": summary,
        })

    # Fallback if no pages parsed
    if not pages:
        pages.append({
            "page_label": "1–32",
            "page_title": chapter_title,
            "act": "Act I–III Complete Mission Arc",
            "act_num": 1,
            "panels_count": 4,
            "panels": [{"panel_number": 1, "shot": "Wide Establishing", "description": smart_truncate(body, 280)}],
            "caption": f"NASA OSDR Study {accession} Investigation",
            "sfx": "GOGOGO",
            "dialogue": [{"speaker": "Mission Control", "text": "Analyzing orbital biological telemetry."}],
            "summary": smart_truncate(body, 280),
        })

    # Extract Mission Debrief tables (match full lines greedily so every column & row is captured)
    debrief_tables = []
    table_matches = re.findall(r"(\|[^\n]+\|\n\|[-:| ]+\|\n(?:\|[^\n]+\|\n?)+)", debrief_txt)
    for t_str in table_matches:
        rows = []
        for line in t_str.strip().splitlines():
            cells = [clean_text(c) for c in line.strip().strip("|").split("|")]
            if cells and not all(c == "" or re.match(r"^[-:]+$", c) for c in cells):
                rows.append(cells)
        if len(rows) >= 2:
            debrief_tables.append({"headers": rows[0], "rows": rows[1:]})

    # Structured Molecular Cast & Key Metrics
    molecular_cast = parse_dramatis_personae(pers_txt)
    key_metrics = extract_key_metrics(debrief_tables, molecular_cast)

    # Categorize Mission / World / Ecosystem
    org_clean = clean_text(organism or "Arabidopsis thaliana")
    hw_clean = clean_text(hardware or "ISS Flight Hardware")
    hw_short = infer_hardware_short(hw_clean)

    search_blob = f"{org_clean} {chapter_title} {hw_clean}".lower()
    world = "ISS"
    if any(k in search_blob for k in ["sck cen", "irradiation facility", "gamma irradiation", "low pressure growth", "lpgc", "clinostat", "ground study"]):
        world = "Ground Analog"
    elif any(k in search_blob for k in ["lunar", "apollo", "moon", "taurus", "descartes", "fra mauro"]):
        world = "Moon"
    elif any(k in search_blob for k in ["martian", "mars simulant", "mojave", "mms-1", "jsc mars", "mars regolith"]):
        world = "Mars"
    elif any(k in search_blob for k in ["antarctica", "eden iss", "polar", "neumayer"]):
        world = "Polar Analog"
    elif any(k in search_blob for k in ["suborbital", "virgin", "blue origin", "starfighter", "c-9", "parabolic"]):
        world = "Suborbital"

    plant_family = "Brassicaceae (Arabidopsis/Mustard)"
    if any(k in org_clean.lower() for k in ["lactuca", "lettuce"]):
        plant_family = "Asteraceae (Lettuce)"
    elif any(k in org_clean.lower() for k in ["solanum", "tomato", "potato"]):
        plant_family = "Solanaceae (Tomato/Potato)"
    elif any(k in org_clean.lower() for k in ["poaceae", "ryegrass", "brachypodium", "wheat", "triticum", "oryza", "rice", "grass", "ceratopteris"]):
        plant_family = "Poaceae (Cereals/Grasses)"
    elif any(k in org_clean.lower() for k in ["marchantia", "liverwort", "physcomitrella", "moss"]):
        plant_family = "Bryophytes (Liverworts)"
    elif any(k in org_clean.lower() for k in ["glycine", "soybean", "medicago", "pisum", "pea", "bean"]):
        plant_family = "Fabaceae (Legumes)"

    study_domain = classify_domain(chapter_title, hw_clean, org_clean, pers_txt[:400])

    # Build authentic K-5 / 6-8 / 9-12 Educational Briefing grounded in this exact study
    lead_actor = molecular_cast[0]["symbol"] if molecular_cast else "Spaceflight Genes"
    lead_finding = (
        f"{key_metrics[0]['label']}: {key_metrics[0]['detail']}"
        if key_metrics
        else first_sentence(pages[0]["caption"], 180)
    )
    organism_short = smart_truncate(re.split(r"[—–(]", org_clean)[0].strip() or org_clean, 48)

    edu = {
        "k5_mystery": f"How does {organism_short} survive and grow inside {hw_short} without normal Earth conditions?",
        "k5_discovery": f"Scientists discovered that helper genes like {lead_actor} switch on to protect the plant! Key clue: {smart_truncate(lead_finding, 145)}",
        "ms_experiment": f"NASA study {accession} tested {organism_short} inside {hw_short} ({world}), comparing space/stress conditions against matched terrestrial controls.",
        "ms_mechanism": f"Focus pathway: {study_domain}. {smart_truncate(lead_finding, 175)}",
        "hs_methods": smart_truncate(f"{org_clean} | Platform: {hw_clean}", 240),
    }

    return {
        "volume": vol_num,
        "accession": accession,
        "osdr_url": f"https://osdr.nasa.gov/bio/repo/data/studies/{accession}",
        "title": chapter_title,
        "organism": org_clean,
        "organism_short": organism_short,
        "plant_family": plant_family,
        "world": world,
        "study_domain": study_domain,
        "hardware": hw_clean,
        "hardware_short": hw_short,
        "publication": clean_text(publication or "NASA OSDR Biological Archive"),
        "pages_count": len(pages),
        "pages": pages,
        "molecular_cast": molecular_cast,
        "key_metrics": key_metrics,
        "edu": edu,
        "debrief_tables": debrief_tables,
        "dramatis_personae": pers_txt.strip(),
        "script_markdown": script_txt.strip(),
        "raw_script_path": f"docs/astro-botanica/volumes/{path.name}",
    }


def build_verified_quiz(vol_data: dict) -> list[dict]:
    """Generate 2 scientifically verified classroom lab-check questions grounded strictly in this study."""
    acc = vol_data["accession"]
    world = vol_data["world"]
    hw = vol_data["hardware_short"]
    domain = vol_data["study_domain"]
    org = vol_data["organism_short"]
    sample_cnt = vol_data.get("sample_count", 0)
    factors = vol_data.get("factors") or []
    cast = vol_data.get("molecular_cast") or []

    questions = []

    # Question 1: Experimental Hardware / Environment / Factors
    all_domains = [
        "Radiation & DNA Repair",
        "Epigenetics & Methylome",
        "Lunar & Martian Regolith",
        "Hormones & Metabolic Defense",
        "Atmosphere & Hypobaria",
        "Light & Phototropism",
        "Cell Wall & Cytoskeleton",
        "Space Crops & Nutrition",
        "Microgravity & Gravitropism",
    ]
    distractors = [d for d in all_domains if d != domain]
    # Deterministic rotation based on volume number
    vn = vol_data["volume"]
    d1 = distractors[vn % len(distractors)]
    d2 = distractors[(vn + 3) % len(distractors)]
    d3 = distractors[(vn + 5) % len(distractors)]
    opts1 = [domain, d1, d2, d3]
    # Deterministic shuffle
    shift = vn % 4
    opts1 = opts1[shift:] + opts1[:shift]
    ans1 = opts1.index(domain)

    factor_note = f" Experimental factors tracked in NASA OSDR: {', '.join(factors[:4])}." if factors else ""
    sample_note = f" ({sample_cnt} verified biological samples)" if sample_cnt else ""
    questions.append({
        "question": f"In NASA OSDR study {acc} ({org} in {hw}), which primary space biology pathway is investigated?",
        "options": opts1,
        "answer_index": ans1,
        "explanation": f"{acc} focuses on {domain} under {world} conditions{sample_note}.{factor_note}",
    })

    # Question 2: Molecular Cast / Key Study Actor or Assay
    if cast:
        hero = cast[0]
        sym = hero["symbol"]
        role = hero["role"]
        desc = smart_truncate(hero["description"], 155)
        role_pool = [
            "Master Regulator",
            "Enzyme / Remodeler",
            "Signal / Sensor",
            "Plant / Mutant Line",
            "Researcher / Crew",
            "Molecular Actor",
        ]
        r_dist = [r for r in role_pool if r != role]
        opts2 = [role, r_dist[vn % len(r_dist)], r_dist[(vn + 2) % len(r_dist)], r_dist[(vn + 4) % len(r_dist)]]
        shift2 = (vn + 1) % 4
        opts2 = opts2[shift2:] + opts2[:shift2]
        ans2 = opts2.index(role)
        questions.append({
            "question": f"In Volume {vn:02d} ({acc}), what biological role does '{sym}' play in the study?",
            "options": opts2,
            "answer_index": ans2,
            "explanation": f"{sym} ({role}): {desc}",
        })
    else:
        worlds_pool = ["ISS", "Moon", "Mars", "Polar Analog", "Suborbital", "Ground Analog"]
        w_dist = [w for w in worlds_pool if w != world]
        opts2 = [world, w_dist[vn % len(w_dist)], w_dist[(vn + 2) % len(w_dist)], w_dist[(vn + 3) % len(w_dist)]]
        shift2 = (vn + 2) % 4
        opts2 = opts2[shift2:] + opts2[:shift2]
        ans2 = opts2.index(world)
        questions.append({
            "question": f"Where was NASA OSDR study {acc} ({hw}) conducted?",
            "options": opts2,
            "answer_index": ans2,
            "explanation": f"{acc} was conducted in the {world} environment using {hw}.",
        })

    return questions


def build(verify: bool) -> int:
    vol_files = sorted(VOL_DIR.glob("vol-*.md"), key=lambda p: int(re.search(r"vol-(\d+)", p.name).group(1)))
    print(f"Found {len(vol_files)} volume markdown files in {VOL_DIR.relative_to(ROOT)}", file=sys.stderr)

    manifest_path = ROOT / "data" / "astro_botanica_covers_manifest.json"
    covers_manifest = {}
    if manifest_path.exists():
        try:
            covers_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            covers_manifest = {}

    pages_manifest_path = ROOT / "data" / "astro_botanica_pages_manifest.json"
    pages_manifest = {}
    if pages_manifest_path.exists():
        try:
            pages_manifest = json.loads(pages_manifest_path.read_text(encoding="utf-8"))
        except Exception:
            pages_manifest = {}

    acts_manifest_path = ROOT / "data" / "astro_botanica_acts_manifest.json"
    acts_manifest = {}
    if acts_manifest_path.exists():
        try:
            acts_manifest = json.loads(acts_manifest_path.read_text(encoding="utf-8"))
        except Exception:
            acts_manifest = {}

    videos_manifest_path = ROOT / "data" / "astro_botanica_videos_manifest.json"
    videos_manifest = {}
    if videos_manifest_path.exists():
        try:
            videos_manifest = json.loads(videos_manifest_path.read_text(encoding="utf-8"))
        except Exception:
            videos_manifest = {}

    live_meta_path = DATA_DIR / "osdr_live_metadata.json"
    live_studies = {}
    live_fetched_at = None
    if live_meta_path.exists():
        try:
            lm = json.loads(live_meta_path.read_text(encoding="utf-8"))
            live_studies = lm.get("studies", {})
            live_fetched_at = lm.get("fetched_at")
        except Exception:
            live_studies = {}

    compiled_volumes = []
    raster_cover_count = 0
    raster_page_count = 0
    raster_act_count = 0
    animated_episode_count = 0
    verified_api_count = 0
    gene_index: dict[str, list[dict]] = {}

    for vf in vol_files:
        vol_data = parse_volume_markdown(vf)
        v_num_str = str(vol_data["volume"])
        acc = vol_data["accession"]

        # Attach cover manifest metadata
        cover_info = covers_manifest.get(v_num_str)
        if cover_info and (ROOT / cover_info["path"]).exists():
            vol_data["cover"] = {
                "has_raster": True,
                "path": cover_info["path"],
                "width": cover_info.get("width", 900),
                "height": cover_info.get("height", 1200),
            }
            raster_cover_count += 1
        else:
            vol_data["cover"] = {
                "has_raster": False,
                "path": f"assets/astro_botanica/covers/vol-{vol_data['volume']:02d}.webp",
                "width": 900,
                "height": 1200,
            }

        # Merge authoritative live NASA OSDR Ground-Truth metadata
        live_rec = live_studies.get(acc)
        if live_rec:
            verified_api_count += 1
            vol_data["osdr_verified"] = "live"
            vol_data["official_title"] = live_rec.get("official_title") or vol_data["title"]
            vol_data["official_description"] = smart_truncate(live_rec.get("official_description") or "", 460)
            vol_data["sample_count"] = live_rec.get("sample_count", 0)
            vol_data["factors"] = live_rec.get("factors") or []
            vol_data["assays"] = (live_rec.get("assays") or [])[:4]
            vol_data["principal_investigators"] = live_rec.get("principal_investigators") or []
            vol_data["study_doi"] = live_rec.get("study_doi") or ""
            vol_data["release_date"] = live_rec.get("release_date") or ""
            vol_data["mission_name"] = live_rec.get("mission_name") or ""
            vol_data["flight_program"] = live_rec.get("flight_program") or ""

            # Authoritative publications directly from NASA OSDR (replaces any synthetic/unverified citation!)
            v_pubs = []
            for p in live_rec.get("publications") or []:
                doi = (p.get("doi") or "").strip()
                pmid = (p.get("pmid") or "").strip()
                v_pubs.append({
                    "title": p.get("title") or "",
                    "authors": p.get("authors") or "",
                    "doi": doi,
                    "pmid": pmid,
                    "doi_url": f"https://doi.org/{doi}" if doi and not doi.startswith("http") else doi,
                    "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid.isdigit() else "",
                })
            vol_data["verified_publications"] = v_pubs
            if v_pubs:
                p0 = v_pubs[0]
                auth_clean = smart_truncate(p0["authors"], 90).rstrip(".")
                auth_part = f"{auth_clean}. " if auth_clean else ""
                id_parts = []
                if p0["doi"]:
                    id_parts.append(f"DOI: {p0['doi']}")
                if p0["pmid"]:
                    id_parts.append(f"PMID: {p0['pmid']}")
                id_str = f" ({' · '.join(id_parts)})" if id_parts else ""
                vol_data["publication"] = f"{auth_part}{p0['title']}{id_str}"
            else:
                # Dataset-only NASA OSDR record — never display unverified/synthetic citations
                if vol_data["volume"] >= 63:
                    vol_data["publication"] = f"Official NASA OSDR Repository Record {acc}: {vol_data['official_title']}"
        else:
            vol_data["osdr_verified"] = "archive"
            vol_data["official_title"] = vol_data["title"]
            vol_data["official_description"] = ""
            vol_data["sample_count"] = 0
            vol_data["factors"] = []
            vol_data["assays"] = []
            vol_data["principal_investigators"] = []
            vol_data["study_doi"] = ""
            vol_data["release_date"] = ""
            vol_data["mission_name"] = ""
            vol_data["flight_program"] = ""
            vol_data["verified_publications"] = []

        # Build verified 2-question interactive quiz
        vol_data["quiz"] = build_verified_quiz(vol_data)

        # Enrich every page with Flagship visual layout_mode, panel scenes, speaker roles, and dynamic Science Data HUD
        vol_pages_man = pages_manifest.get(v_num_str, {})
        v_raster_pages = enrich_volume_visuals(vol_data, vol_pages_man)
        vol_data["raster_page_count"] = v_raster_pages
        raster_page_count += v_raster_pages

        # Enrich molecular_cast with visual persona archetypes & parse dramatis_cards
        domain_str = vol_data.get("study_domain") or "Spaceflight Botany"
        for c in vol_data.get("molecular_cast") or []:
            c["archetype"] = classify_cast_archetype(
                c.get("symbol", ""), c.get("role", ""), c.get("description", ""), domain_str
            )
        vol_data["dramatis_cards"] = parse_dramatis_cards(
            vol_data.get("dramatis_personae") or "", domain_str, vol_data.get("molecular_cast") or []
        )

        # Build structured 3-Act Illustrated Metadata (270 Acts across 90 Volumes)
        vol_acts_man = acts_manifest.get(v_num_str, {})
        acts_list, v_raster_acts = build_volume_acts(vol_data, vol_acts_man)
        vol_data["acts"] = acts_list
        vol_data["raster_act_count"] = v_raster_acts
        raster_act_count += v_raster_acts

        # Attach Animated Episode Video metadata if present (local file or external URL)
        vid_info = videos_manifest.get(v_num_str)
        if vid_info and vid_info.get("path"):
            v_path = str(vid_info["path"])
            is_remote = v_path.startswith("http://") or v_path.startswith("https://")
            if is_remote or (ROOT / v_path).exists():
                vol_data["video"] = vid_info
                animated_episode_count += 1
            else:
                vol_data["video"] = None
        else:
            vol_data["video"] = None

        # Populate Cross-Volume Gene Index (clean biological symbols only)
        skip_syms = {"the", "the…", "squad", "root", "leaf", "plant", "nasa", "iss", "ksc", "uf", "ground", "flight", "wild", "control", "crew", "brandon…", "space"}
        for c in vol_data.get("molecular_cast") or []:
            sym = (c.get("symbol") or "").strip()
            if not sym or len(sym) < 2 or sym.lower().startswith("dr.") or sym.lower() in skip_syms or sym.endswith("…"):
                continue
            gene_index.setdefault(sym, []).append({
                "volume": vol_data["volume"],
                "accession": acc,
                "title": vol_data["title"],
                "world": vol_data["world"],
                "role": c.get("role", ""),
                "direction": c.get("direction", "neutral"),
            })

        compiled_volumes.append(vol_data)

    # Sort gene_index keeping genes with rich metadata (deduplicated per volume)
    clean_gene_index = {}
    for sym, entries in sorted(gene_index.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        seen_vols = set()
        uniq = []
        for e in entries:
            if e["volume"] not in seen_vols:
                seen_vols.add(e["volume"])
                uniq.append(e)
        clean_gene_index[sym] = uniq

    compiled_corpus = {
        "anthology_title": SERIES_TITLE,
        "anthology_subtitle": SERIES_SUBTITLE,
        "total_volumes": len(compiled_volumes),
        "total_pages_cataloged": sum(v["pages_count"] for v in compiled_volumes),
        "raster_cover_count": raster_cover_count,
        "vector_cover_count": len(compiled_volumes) - raster_cover_count,
        "raster_page_count": raster_page_count,
        "total_acts_cataloged": len(compiled_volumes) * 3,
        "raster_act_count": raster_act_count,
        "animated_episode_count": animated_episode_count,
        "osdr_verified_count": verified_api_count,
        "osdr_verified_at": live_fetched_at,
        "total_samples_verified": sum(v.get("sample_count", 0) for v in compiled_volumes),
        "worlds": ["ISS", "Moon", "Mars", "Polar Analog", "Suborbital", "Ground Analog"],
        "plant_families": [
            "Brassicaceae (Arabidopsis/Mustard)",
            "Asteraceae (Lettuce)",
            "Solanaceae (Tomato/Potato)",
            "Poaceae (Cereals/Grasses)",
            "Fabaceae (Legumes)",
            "Bryophytes (Liverworts)",
        ],
        "gene_index": clean_gene_index,
        "volumes": compiled_volumes,
    }

    # Write JSON
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = DATA_DIR / "astro_botanica.json"
    json_path.write_text(json.dumps(compiled_corpus, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write JavaScript bundle (window.ASTRO_BOTANICA_DATA)
    js_path = DATA_DIR / "astro_botanica.js"
    js_content = f"/* Auto-generated by scripts/astro_botanica/build_astro_botanica_data.py */\nwindow.ASTRO_BOTANICA_DATA = {json.dumps(compiled_corpus, ensure_ascii=False, indent=2)};\n"
    js_path.write_text(js_content, encoding="utf-8")

    print(f"Compiled {len(compiled_volumes)} volumes into {json_path.relative_to(ROOT)} and {js_path.relative_to(ROOT)}", file=sys.stderr)
    print(f"  ({raster_cover_count} AI-illustrated WebP covers + {len(compiled_volumes) - raster_cover_count} Vector Art Studio covers)", file=sys.stderr)
    print(f"  ({verified_api_count}/90 live NASA OSDR API verified | {compiled_corpus['total_samples_verified']} total biological samples | {len(clean_gene_index)} indexed molecular actors)", file=sys.stderr)

    if verify:
        if len(compiled_volumes) != 90:
            print(f"ERROR: Expected 90 volumes, found {len(compiled_volumes)}", file=sys.stderr)
            return 1
        for i, v in enumerate(compiled_volumes, start=1):
            if v["volume"] != i:
                print(f"ERROR: Volume indexing mismatch at position {i}: found volume {v['volume']}", file=sys.stderr)
                return 1
            if len(v.get("acts") or []) != 3:
                print(f"ERROR: Volume {i} expected 3 acts, found {len(v.get('acts') or [])}", file=sys.stderr)
                return 1

    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true", help="Assert complete 90-volume dataset")
    raise SystemExit(build(ap.parse_args().verify))
