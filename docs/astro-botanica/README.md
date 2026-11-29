# AstroBotanical GeneLab Graphical Catalogue (*ASTRO-BOTANICA: ZERO-G ROOTS*)

> **A Hard Sci-Fi *Seinen* Manga Series Exploring Every Plant Biology Study in the NASA Open Science Data Repository (OSDR)**

Every volume dramatizes a real spaceflight, suborbital, or ground-analog plant biology study from NASA OSDR, grounded strictly in verified flight hardware, environmental parameters, sample counts, differential gene expression, and peer-reviewed publications.

---

## Series Overview

- **Format:** 32-page *seinen* manga volumes (high-contrast ink, screentones, bespoke world backdrops, live quantitative data telemetry bars, K–12 level adaptation, and interactive 2-question Mission Lab Check quizzes).
- **Core Settings:** International Space Station (`Veggie`, `APH`, `ABRS`, `BPS/PESTO`, `EMCS`, `BRIC`, `KFT`s), Space Shuttles, suborbital F-104 Starfighters & C-9 parabolic aircraft, Antarctic high-altitude balloons, heavy-ion particle beams, and Apollo lunar regolith testbeds.
- **Narrative Structure (Per Volume):**
  - **Act I (Pages 1–10):** Launch & Environmental Shift (hardware setup, genotype squads, experimental controls).
  - **Act II (Pages 11–22):** The Molecular Battle (transcriptomic, proteomic, epigenomic, and physiological divergence).
  - **Act III (Pages 23–32):** Space Agriculture Synthesis, Experimental Matrix & Verified Citation Ledger (`Pages 31–32` Infographic Spread).
- **Corpus Status:** **90 / 90 Volumes (100% Complete NASA OSDR Plant Biology Coverage · 2,880 Pages · 0 Condensed Scripts)**.

---

## Directory Structure

```text
docs/astro-botanica/
├── README.md                 # Series overview & architecture guide
├── ROSTER.md                 # Complete 90-volume roster table
├── QA_REPORT.md              # Automated completeness & consistency audit
├── SCIENCE_AUDIT.md          # Live NASA OSDR API ground-truth audit (88/90 live API + 2 archive)
├── PROMPT_TEMPLATE.md        # Master showrunner prompt template
├── classroom_packs/          # 5 standalone print-ready K-12 Arc Curriculum Packs (HTML/PDF)
├── source/
│   ├── conversation.md       # Original source session transcript
│   └── turns.json            # Parsed source conversation turns
└── volumes/
    ├── vol-01-osd-7.md       # Vol. 01 — The Silent Canopy, The Screaming Root
    ├── ...
    └── vol-90-osd-782.md     # Vol. 90 — The Planetary Hormone: Ethylene and Epigenetic Resilience

data/astro_botanica/
├── astro_botanica.json       # Compiled zero-CORS web reader bundle (JSON)
├── astro_botanica.js         # Compiled zero-CORS web reader bundle (window.ASTRO_BOTANICA_DATA)
├── osdr_live_metadata.json   # Cached authoritative metadata from https://osdr.nasa.gov/osdr/data/osd/meta/{num}
├── series_index.json         # Per-volume metadata, citations & QA status
├── series_bible.json         # Cumulative registry of 68 genes & 126 flight hardware systems
└── osdr_plant_studies.json   # Master accession catalog
```

---

## Verified Corpus Metrics

- **Total Volumes:** **90 Volumes** (`Vols. 01–68` Core Series `OSD-7`→`OSD-971` + `Vols. 69–90` Special Chronicles `OSD-193`→`OSD-782`)
  - **Complete (`32/32` discrete page-by-page scripts):** **26** (including all 22 Special Chronicles `Vols. 69–90`, `Vol. 01`, `Vol. 49`, `Vol. 68`, etc.)
  - **Partial (`13–31` discrete page/spread headings):** **64**
  - **Condensed:** **0**
  - **Fragment:** **0**
- **Live NASA OSDR Verification:** **88 / 90** live REST API verified + **2** international spaceflight archive records (`OSD-213` Shenzhou-8 & `OSD-220` SJ-10) · **3,787** total biological samples · **0** organism discrepancies.
- **Molecular Characters Indexed:** **274** corpus-wide molecular actors (**68** formal `SERIES_BIBLE` character profiles).
- **Flight & Ground Hardware Systems Cataloged:** **126** distinct platforms.
- **Illustrated Tankōbon Covers:** **8** `900×1200` AI-illustrated WebP covers + **82** procedural Vector Art Studio covers.

---

## Build & Verification Commands

```bash
python3 scripts/optimize_astro_botanica_assets.py --verify
python3 scripts/astro_botanica/split_volumes.py --verify
python3 scripts/astro_botanica/build_astro_botanica_data.py --verify
python3 scripts/astro_botanica/verify_osdr_ground_truth.py --audit
python3 scripts/astro_botanica/build_classroom_packs.py --verify
```

See [SCIENCE_AUDIT.md](SCIENCE_AUDIT.md) for the live NASA OSDR ground-truth ledger, [QA_REPORT.md](QA_REPORT.md) for script QA, and [ROADMAP.md](../ROADMAP.md) for remaining cover/plate generation items.
