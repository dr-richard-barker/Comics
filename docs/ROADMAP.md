# CoSE Science Comics & AstroBotanical GeneLab Graphical Catalogue: Engineering Roadmap & Backlog

This document records the prioritized milestones and remaining image-pass backlog for the **CoSE Science Comics** ecosystem ([index.html](file:///Users/drb_laptop/Documents/Comics/index.html)), synthesizing 114 open-source research projects, 10 flagship graphic novels (*The CoSE Chronicles*), and the 90-volume *AstroBotanical GeneLab Graphical Catalogue* (*ASTRO-BOTANICA: ZERO-G ROOTS*).

---

## 🎯 Current Focus: Final Image Generation Passes (Option 2 + `TODO-1`)
- **Status:** `IN_PROGRESS (Next gemini-3.1-flash-image quota window unlocks at 2026-11-29T06:19:58Z)`
- **Completed Cover Assets (`8` WebP Covers Live at `900×1200`):**
  - **Vol. 01 (`OSD-7`):** *The Silent Canopy, The Screaming Root* (`assets/astro_botanica/covers/vol-01.webp`)
  - **Vol. 05 (`OSD-22`):** (`assets/astro_botanica/covers/vol-05.webp`)
  - **Vol. 10 (`OSD-46`):** (`assets/astro_botanica/covers/vol-10.webp`)
  - **Vol. 18 (`OSD-147`):** (`assets/astro_botanica/covers/vol-18.webp`)
  - **Vol. 50 (`OSD-594`):** (`assets/astro_botanica/covers/vol-50.webp`)
  - **Vol. 58 (`OSD-745`):** (`assets/astro_botanica/covers/vol-58.webp`)
  - **Vol. 66 (`OSD-883`):** (`assets/astro_botanica/covers/vol-66.webp`)
  - **Vol. 74 (`OSD-416`):** *The Epigenetic Imprint: Bisulfite Methylomes in Orbit* (`assets/astro_botanica/covers/vol-74.webp`)
- **Remaining Key Tentpole Covers Queued:**
  - **Vol. 16 (`OSD-136`):** *Five Days Old in Thin Air* (Arc II Premiere: Hypobaric low-pressure growth)
  - **Vol. 45 (`OSD-476`):** *First Roots in Lunar Dust* (Apollo 11/12/17 lunar regolith milestone)
  - **Vol. 51 (`OSD-615`):** *Walls Woven in Zero-G* (Arc IV Premiere: 155-antibody glycome profiling)
  - **Vol. 68 (`OSD-971`):** *The Polyamine Shield* (Core Series Climax: Putrescine metabolic rescue)
  - **Vol. 90 (`OSD-782`):** *The Planetary Hormone* (Arc V / Series Finale: Ethylene & chromatin resilience)

---

## 📋 Saved Backlog & Completed Milestones

### TODO-1: Final 3 Plates for *The CoSE Chronicles* (67/70 = 95.7% Complete)
- **Origin:** Option 1
- **Status:** `IN_PROGRESS — Only 3 Plates Remaining!`
- **Goal:** Complete the final **3** illustrated `1400×788` WebP plates for *The CoSE Chronicles* (following commit `f2c0748`, which landed 9 plates across Vols. 08–10) to achieve **70/70 (100%) AI-illustrated plates** with zero vector fallbacks.
- **Remaining 3 Asset Plates:**
  - **Vol. 09 (*Mission Control Everywhere: Citizen Science & Open Phenomics*):**
    - `assets/novels/vol-09-mission-control-everywhere/page-06.webp` (*A Global Constellation Linked to Orbit* — orbital view of glowing classroom telemetry arcs converging on the ISS)
  - **Vol. 10 (*The Closed-Loop Frontier: Bioregenerative Life Support Systems*):**
    - `assets/novels/vol-10-the-closed-loop-frontier/page-05.webp` (*Surviving the Night, Welcoming the Sun* — first lunar sunrise over Shackleton Rim solar towers & Artemis City domes)
    - `assets/novels/vol-10-the-closed-loop-frontier/page-06.webp` (*The Living Bridge to the Stars* — panoramic lunar conservatory ensemble finale looking toward Earth and Mars)
- **Acceptance Criteria:**
  - All 3 WebP plates generated at `1400×788`, optimized via `scripts/optimize_novel_assets.py`.
  - `python3 scripts/build_graphic_novels.py --verify` outputs `70 AI-illustrated WebP plates + 0 Marvel/Manga Vector Art Studio plates`.

---

### TODO-2: Deep Script Expansion & Panel Detailing (`0` Condensed Volumes)
- **Origin:** Option 3
- **Status:** `COMPLETED ✅ (0 Condensed Volumes Across All 90 Volumes!)`
- **Completed Waves:**
  - **Wave 1:** Expanded Vols. **68 (`OSD-971`)**, **74 (`OSD-416`)**, and **90 (`OSD-782`)** into complete 32/32 NASA OSDR-verified scripts.
  - **Wave 2:** Fixed bullet-page heading recognition (`- **Page N:**`) across `split_volumes.py` and `build_astro_botanica_data.py` (reaching `0` condensed core volumes) and expanded all 4 Special Chronicles Suite flagships (**Vol. 69 `OSD-193`**, **Vol. 75 `OSD-428`**, **Vol. 80 `OSD-496`**, **Vol. 89 `OSD-655`**) into complete 32/32 NASA OSDR-verified scripts.
  - **Wave 3:** Expanded all 16 remaining Special Chronicle volumes (**Vols. 70–73**, **76–79**, **81–88** — including aligning `Vol. 70 / OSD-282` to `Banti et al. 2010` and `Vol. 88 / OSD-622` to NASA's 73-day `STS-110` ISS `PESTO` `USU-Apogee` dwarf wheat mission `Stutte et al. 2006`) into full **32/32 discrete page-by-page scripts**!
- **Verified Output:** `split_volumes.py --verify` reports `volumes=90 status={'complete': 26, 'partial': 64} genes=68 hardware=126` (`condensed: 0`).

---

### TODO-3: Concept Constellation Knowledge Graph Expansion
- **Origin:** Option 4
- **Status:** `COMPLETED ✅`
- **Completed Deliverables:** Upgraded `js/constellation.js` into a 3-ring unified radial knowledge graph uniting the 16 Core Concept Stars, all 90 verified AstroBotanical GeneLab Graphical Catalogue volumes (emerald diamond nodes), and all 114 Research Archive issues with 1-click reader deep-linking.

---

### TODO-4: Procedural Web Audio Sound Design Engine
- **Origin:** Option 5
- **Status:** `COMPLETED ✅`
- **Completed Deliverables:** Built `js/astro-botanica-audio.js` (zero external assets, native Web Audio API) featuring muted-by-default toggle, soft orbital habitat ambience, radiation-triggered Geiger counter ticks, tactile page turns, telemetry chirps, and quiz mastery chimes.

---

### TODO-5: Automated Classroom Manga PDF Print Bundles & Distribution Packs
- **Origin:** Option 6
- **Status:** `COMPLETED ✅`
- **Completed Deliverables:**
  - Upgraded `js/astro-botanica-export.js` (`printMangaPDF`) to compile verified Classroom Tankōbon PDF Booklets (Cover + K–12 Educator Guide + Official NASA OSDR Abstract + Spreads + Mission Debrief Ledger + Printable Lab-Check Quiz & Teacher Answer Key).
  - Built `scripts/astro_botanica/build_classroom_packs.py` compiling all 5 standalone print-ready Classroom Arc Curriculum Packs under `docs/astro-botanica/classroom_packs/` (including all 22 expanded Special Chronicles in Arc 5) and wired 1-click links into the `👩‍🏫 Cast, Styles & NGSS Guide` tab.
