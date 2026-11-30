# AstroBotanical GeneLab Graphical Catalogue (*ASTRO-BOTANICA: ZERO-G ROOTS*)

> **A Hard Sci-Fi *Seinen* Manga Series Exploring Every Plant Biology Study in the NASA Open Science Data Repository (OSDR)**

Every volume dramatizes a real spaceflight, suborbital, or ground-analog plant biology study from NASA OSDR, grounded strictly in verified flight hardware, environmental parameters, sample counts, differential gene expression, and peer-reviewed publications.

---

## Verified Corpus Metrics

- **Total Volumes:** **90 / 90 Volumes (`100%` Complete NASA OSDR Plant Biology Coverage · `2,880` Pages)**
  - **Complete (`32/32` verified scripts):** **90**
  - **Partial:** **0**
  - **Condensed:** **0**
  - **Fragment:** **0**
- **Live NASA OSDR Verification:** **88 / 90** live REST API verified + **2** international spaceflight archive records (`OSD-213` Shenzhou-8 & `OSD-220` SJ-10) · **3,787** total biological samples · **0** organism flags · **0** citation discrepancy flags.
- **Molecular Characters Indexed:** **274** corpus-wide molecular actors (**68** formal `SERIES_BIBLE` character profiles).
- **Flight & Ground Hardware Systems Cataloged:** **126** distinct platforms.
- **Illustrated Tankōbon Covers:** **14** `900×1200` AI-illustrated WebP anchor covers + **76** procedural Vector Art Studio covers.
- **Classroom Arc Curriculum Packs:** **5** standalone `.html` + **5** standalone US Letter `.pdf` curriculum books (`docs/astro-botanica/classroom_packs/`).

---

## Build & Verification Commands

```bash
python3 scripts/optimize_astro_botanica_assets.py --verify
python3 scripts/astro_botanica/split_volumes.py --verify
python3 scripts/astro_botanica/build_astro_botanica_data.py --verify
python3 scripts/astro_botanica/verify_osdr_ground_truth.py --audit
python3 scripts/astro_botanica/build_classroom_packs.py --pdf --verify
```

See [SCIENCE_AUDIT.md](SCIENCE_AUDIT.md) for the live NASA OSDR ground-truth ledger, [QA_REPORT.md](QA_REPORT.md) for script QA, and [ROADMAP.md](../ROADMAP.md) for completed milestones.
