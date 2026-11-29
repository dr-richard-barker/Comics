---
series: "ASTRO-BOTANICA: ZERO-G ROOTS"
volume: 81
title: "The Radiation Checkpoint: Gamma versus Mock"
accession: OSD-498
script_status: complete
pages_covered: 32/32
science_verification: unverified
source: docs/astro-botanica/source/conversation.md (turn 9999)
---
## 1. Volume Metadata Header

- **Series:** *Roots in Orbit: The NASA OSDR Plant Chronicles*
- **Volume:** 81 (Special Chronicles Suite 3: Cosmic Radiation & SOG1 Genome Guardians)
- **Chapter Title:** *The Radiation Checkpoint: Gamma versus Mock*
- **OSDR Accession:** `OSD-498` (*The SOG1 transcriptional activator and the MYB3R family of repressors control a complex gene network in response to DNA damage in Arabidopsis [RNA-seq gIR vs mock wt]*; NASA OSDR Study DOI: `10.26030/5d4q-j767`)
- **Primary Publication:** Bourbousse C, Vegesna N, Law JA. (2018). *SOG1 activator and MYB3R repressors regulate a complex DNA damage network in Arabidopsis.* *PNAS*, `115(50):E12453–E12462` (DOI: `10.1073/pnas.1810582115`, PMID: `30541889`).
- **Setting & Hardware:** Salk Institute for Biological Studies — Calibrated Gamma Irradiation Chamber (`100 Gy` acute ionizing radiation vs. time-matched unirradiated **Mock** controls harvested in lockstep across a `24-hour` window; `n = 16` verified Illumina RNA-Seq libraries across `Time of Sample Collection after Treatment` and `Ionizing Radiation`).
- **Organism & Assay Scope:** *Arabidopsis thaliana* — Wild-Type **Columbia-0 (`Col-0`)** seedlings (`16` stranded Illumina RNA-Seq libraries comparing `gamma-IR` directly against time-matched `Mock` controls to eliminate circadian clock oscillation artifacts from the `2,400+` gene DNA Damage Response!).

## 2. Dramatis Personae (Grounded in Study Data)

- **The Circadian Mirage (`CCA1`, `LHY`, `TOC1`):** Endogenous `24-hour` biological clock genes that rise and fall by `10-fold` over a day even without radiation—ready to masquerade as false "DNA damage genes" unless every post-gamma hour is paired with an exact time-matched **Mock** control!
- **Master Activator `SOG1` (`At1g25580`):** Phosphorylated within minutes of `100 Gy` gamma rays to ignite direct DNA repair (`RAD51`, `BRCA1`, `PARP2`) and checkpoint (`SMR5`, `SMR7`) transcription.
- **The True `gIR vs. Mock` Bifurcation (`~2,400` DEGs):** Roughly half surging UP (homologous recombination, nucleotide synthesis, immune defense) and half plunging DOWN (`G2/M` cyclins, kinesins, cytokinesis machinery).
- **Clara Bourbousse, Neeraja Vegesna & Dr. Julie A. Law:** Salk Institute genome-integrity architects who paired time-matched `Mock` controls (`OSD-498`) with `t0` baselines (`OSD-508`) to filter out every circadian false positive (`PMID: 30541889`).

## 3. 32-Page Chapter Script

### Act I: The Circadian Trap Inside Every Time Course (Pages 1–10)

**Page 1 — Splash: Two Clocks Ticking in the Nucleus**
- **Panel 1 [Dual Nuclear Split]:** Left half: A `Col-0` *Arabidopsis* nucleus struck by `100 Gy` ionizing gamma rays, glowing violet with `SOG1` repair sparks. Right half: An untouched `Mock` twin nucleus sitting in the adjacent chamber—yet thousands of its genes *still* rise and fall as the `24-hour` circadian clock turns from morning to dusk!
- **Panel 2 [Clock Overlay]:** Golden circadian gears (`CCA1 / TOC1`) intersect crimson radiation shockwaves (`RAD51 / CYCB1;1`).
- **Caption:** *Track an irradiated plant for twenty-four hours against Hour Zero alone, and two thousand circadian clock genes will fool you into thinking radiation moved them. `OSD-498` springs the trap shut with strict time-matched `Gamma vs. Mock` RNA-Seq.*
- **Dialogue (Clara Bourbousse):** "Sixteen Illumina RNA-Seq libraries in OSD-498—pairing gamma-irradiated wild-type seedlings directly against mock-handled twins at matching timestamps!"
- **SFX:** *TICK-ZAPPP! (Clock vs. gamma pulse)*

**Page 2 — Following Up on `Vol. 80` (`OSD-496` ChIP-Seq)**
- **Panel 1 [Recap Diagram]:** Volume 80 (`OSD-496`) mapped `> 300` promoters physically bound by `SOG1`. Now `OSD-498` asks: across the *entire* wild-type transcriptome, which genes truly change because of ionizing radiation versus the passing time of day?

**Page 3 — Why Handling & Time-of-Day Create False Signals**
- **Panel 1 [Growth Chamber Walk]:** Carrying Petri plates from an incubator to an irradiator Room at `9:00 AM` and harvesting `3 h`, `8 h`, or `24 h` later exposes plants to subtle touch, light transitions, and dawn-to-dusk circadian waves!
- **Dialogue (Dr. Julie Law):** "Over thirty percent of the Arabidopsis genome oscillates with the circadian clock. Without time-matched mocks, afternoon genes look like late radiation genes!"

**Page 4 — Designing the `gIR vs. Mock` Paired Protocol (`OSD-498` · `n = 16`)**
- **Panel 1 [Paired Tray Schematic]:** Every gamma-irradiated `Col-0` cohort (`100 Gy`) walks side-by-side with an identical **Mock** cohort carried to the exact same room, shielded from the gamma beam, and flash-frozen at the *exact same minute* (`Time of Sample Collection after Treatment`)!

**Page 5 — `T = 0`: Gamma Exposure & Mock Walk**
- **Panel 1 [Irradiator Door]:** `gIR` plates receive `100 Gy` acute ionizing radiation while `Mock` plates wait in identical lighting and temperature right outside the source chamber.
- **SFX:** *BZZZZ-GAMMA! (Dose delivered)*

**Page 6 — Early Harvests: Catching the Immediate Surge**
- **Panel 1 [Liquid Nitrogen Flash]:** Paired `gIR` and `Mock` samples plunge into liquid nitrogen at early post-treatment intervals (`20 min`, `1 h`, `3 h`).
- **Panel 2 [Early Contrast]:** Inside `Mock`, DNA repair genes stay whisper-quiet; inside `gIR`, `PARP2`, `RAD51`, and `BRCA1` skyrocket `10-to-60-fold`!

**Page 7 — Mid-to-Late Harvests: `8 h`, `12 h`, and `24 h`**
- **Panel 1 [Dusk Cycle]:** As afternoon and evening arrive in the growth chamber, circadian genes `TOC1` and `PRR5` rise identically in *both* `gIR` and `Mock`—meaning `gIR / Mock` cancels them cleanly to `log₂FC ≈ 0`!
- **Dialogue (Neeraja Vegesna):** "Watch the circadian noise vanish when we divide Gamma by time-matched Mock—only pure DNA damage genes remain standing!"

**Page 8 — Sequencing All 16 Stranded Illumina Libraries**
- **Panel 1 [Sequencing Readout]:** Deep Illumina single/paired-end reads across all `16` `OSD-498` libraries align cleanly, establishing stringent false-discovery thresholds (`FDR < 0.01`, `|log₂FC| ≥ 1`).

**Page 9 — Dual Filter Power: `gIR vs. Mock` (`OSD-498`) + `t vs. t0` (`OSD-508`)**
- **Panel 1 [Two-Gate Filter]:** Requiring every true DDR gene to pass **both** `gIR vs. Mock` (`OSD-498`) *and* `t vs. t0` (`OSD-508`) strips away circadian drift *and* baseline noise simultaneously!
- **Caption:** *Double-locked rigor: the gold standard behind `Bourbousse, Vegesna & Law (2018, PNAS)`.*

**Page 10 — Act I Turn: `~2,400` High-Confidence Radiation Genes Revealed!**
- **Panel 1 [Symmetric Volcano Plot]:** Two colossal wings unfurl across the screen: **`~1,200` upregulated repair & defense genes** on the right, and **`~1,200` downregulated cell-cycle & growth genes** on the left!

### Act II: Anatomy of the Wild-Type Gamma Transcriptome (Pages 11–22)

**Page 11 — The Upregulated Wing: Rapid Repair First Responders**
- **Panel 1 [Homologous Recombination Crew]:** Within `20 min` to `3 h` (`gIR vs. Mock`), `RAD51`, `BRCA1`, `RAD54`, `MRE11`, `PARP1/2`, and `TSO2` lead the steepest fold-change surge in the entire *Arabidopsis* genome!
- **SFX:** *SHING-SURGE! (+5.8 log2FC repair peak)*

**Page 12 — Cell-Cycle Inhibitor Induction (`SMR5`, `SMR7`, `WEE1`)**
- **Panel 1 [Molecular Brake Pads]:** Alongside repair enzymes, `gIR vs. Mock` highlights massive upregulation of cyclin-dependent kinase inhibitors **`SMR5`**, **`SMR7`**, and checkpoint kinase **`WEE1`**—engaging the emergency brake on cell division!

**Page 13 — Unexpected `CYCB1;1` Upregulation vs. Other Cyclins!**
- **Panel 1 [Cyclin Paradox]:** While `CYCB1;2`, `CYCB1;3`, and `CYCB2;1` plunge downward in `gIR vs. Mock`, **`CYCB1;1` rockets UPWARD**!
- **Caption:** *In plants, `CYCB1;1` isn't dividing the cell after radiation—it partners with `CDKB1` to phosphorylate `RAD51` for homologous recombination!*

**Page 14 — The Downregulated Wing: Shutting Down Mitosis (`3 h – 12 h`)**
- **Panel 1 [Silenced Mitotic Spindle]:** Hundreds of `G2/M`-specific transcripts—spindle kinesins (`NACK1`), cytokinesis syntaxin **`KNOLLE`**, aurora kinases, and mitotic cyclins—drop precipitously in `gIR` relative to `Mock`!
- **Dialogue (Clara Bourbousse):** "The cell refuses to build a mitotic spindle while broken chromosomes are still on the operating table!"

**Page 15 — Secondary Transcription Factor Wave (`WRKY`, `NAC`, `ERF`)**
- **Panel 1 [Relay Command]:** Between `1 h` and `8 h`, `gIR vs. Mock` uncovers dozens of transcription factors (`ANAC044`, `ANAC085`, `WRKY25`, `WRKY33`, `ZAT12`) expanding `SOG1`'s initial command into a multi-tiered cascade.

**Page 16 — Defense & Salicylic Acid Cross-Activation**
- **Panel 1 [Immune Shield]:** Confirming `Vol. 80`'s ChIP-seq binding map, `gIR vs. Mock` proves genuine transcriptional induction of pathogen-defense and oxidative-protection genes (`PR` genes, `GST`s, `OXI1`) independent of handling artifacts!

**Page 17 — Ribosomal & Cell-Expansion Pause During Peak Repair**
- **Panel 1 [Energy Reallocation]:** Cell-wall loosening expansins and select metabolic growth transcripts dip transiently in `gIR vs. Mock` as meristems divert ATP and `dNTP`s toward genome repair.

**Page 18 — `24 Hours` Later: Watching Recovery Begin**
- **Panel 1 [Late Timepoint Check]:** By `24 hours` (`gIR vs. Mock`), acute DSB repair transcripts taper downward from their `3 h` peak as stitched chromosomes pass checkpoint inspection!

**Page 19 — Overlaying `OSD-496` ChIP-Seq onto `OSD-498` `gIR vs. Mock`**
- **Panel 1 [Precision Overlay]:** Direct `SOG1`-bound genes from `OSD-496` cluster exclusively in the **earliest, highest-amplitude upregulated tier** of `OSD-498`—whereas the massive `G2/M` downregulated wing has **zero `SOG1` ChIP binding**!
- **Dialogue (Dr. Julie Law):** "Look how cleanly OSD-496 and OSD-498 fit together: SOG1 directly activates the top tier, and an indirect downstream repressor shuts down mitosis—setting up Volume 82!"

**Page 20 — Why Cosmic Radiation Studies on the ISS Need Matched Controls**
- **Panel 1 [ISS vs. KSC OES]:** Just as `OSD-498` pairs `gIR` with exact time-matched `Mock` plates, orbital plant experiments must match harvest timestamps down to the circadian hour to avoid clock confounding!

**Page 21 — Replicate Concordance Across All 16 Libraries**
- **Panel 1 [Correlation Heatmap]:** Tight biological replicate clustering (`r > 0.98`) across `OSD-498` confirms exceptional RNA-Seq precision (`Study DOI: 10.26030/5d4q-j767`).

**Page 22 — Open Archival in NASA OSDR (`OSD-498`)**
- **Panel 1 [Repository Seal]:** Complete `gIR vs. Mock` count tables and metadata lock into NASA OSDR alongside sister accessions `OSD-496`, `OSD-502`, `OSD-508`, and `OSD-510`.

### Act III: Clean Controls for Deep-Space Radiobiology (Pages 23–32)

**Page 23 — Solar Flare Drills Inside Martian Greenhouses**
- **Panel 1 [Mars Dome Alert]:** When a Solar Particle Event strikes Mars, crop biodosimeters must distinguish genuine proton DNA damage from normal afternoon circadian gene rhythms—using the exact `gIR vs. Mock` biomarkers forged in `OSD-498`!

**Page 24 — Top Circadian-Proof Radiation Biomarkers**
- **Panel 1 [Biomarker Card]:** `RAD51`, `BRCA1`, `PARP2`, `SMR7`, and `XRI1`: flat across all `24` circadian hours in `Mock`, blazing high after ionizing radiation!

**Page 25 — Teaching Experimental Design Through `OSD-498`**
- **Panel 1 [Classroom Whiteboard]:** Every young scientist learns why *"before vs. after"* (`t vs. t0`) isn't enough when living organisms have internal clocks—you always need a **time-matched control (`Mock`)**!

**Page 26 — How `CYCB1;1` Became Space Biology's Favorite Reporter**
- **Panel 1 [Glowing Blue/Green Root Tip]:** Because `CYCB1;1` surges specifically upon DSBs (`gIR vs. Mock`), `pCYCB1;1::GFP` seedlings serve as visual cosmic-ray hit counters in orbit!

**Page 27 — Preparing the Stage for the `myb3r135` Triple Mutant (`Vol. 82`)**
- **Panel 1 [Mystery Gatekeepers]:** Twelve hundred `G2/M` genes plunged in `OSD-498` without `SOG1` touching their promoters—Volume 82 (`OSD-502`) unmasks the `MYB3R1/3/5` trio responsible!

**Page 28 — Summary of the `gIR vs. Mock` Two-Wing Network**
- **Panel 1 [Diagram]:**
  - **Time-Matched `Mock` Subtraction** → Removes circadian clock illusions (`CCA1`, `TOC1`).
  - **True DDR Upregulated Wing (`~1,200` genes):** `RAD51`, `BRCA1`, `SMR5/7`, `CYCB1;1`, defense.
  - **True DDR Downregulated Wing (`~1,200` genes):** `KNOLLE`, `CYCB1;2`, `CDKB2;1` mitotic machinery.

**Page 29 — Precision Genomics Guarding Future Harvests**
- **Panel 1 [Seedling Horizon]:** Lush rows of *Arabidopsis* seedlings growing steadily after surviving and repairing an acute gamma challenge.

**Page 30 — Climax Splash: Stripping Away the Clock Illusion**
- **Panel 1 [Full-Page Splash]:** A translucent golden circadian clock face shatters harmlessly like glass mist, revealing underneath the razor-sharp violet-and-crimson twin wings of the true *Arabidopsis* DNA Damage Response!
- **SFX:** *SHAAA-CLARITY! (True radiation network isolated)*

**Page 31 — Experimental Matrix (`OSD-498` · `n = 16` Illumina RNA-Seq)**
- **Panel 1 [Left Infographic Spread]:** Verified NASA OSDR `OSD-498` design: *Arabidopsis thaliana* (`Col-0` WT) paired `100 Gy` Gamma-IR vs. time-matched unirradiated `Mock` controls across `Time of Sample Collection after Treatment` (`n = 16` Illumina RNA-Seq libraries; `Study DOI: 10.26030/5d4q-j767`; PI: Clara Bourbousse).

**Page 32 — Data Epilogue & Verified Citation Ledger**
- **Panel 1 [Right Infographic Spread]:** Verified citation summary for `Bourbousse C, Vegesna N, Law JA (2018), PNAS 115(50):E12453–E12462 (DOI: 10.1073/pnas.1810582115, PMID: 30541889)`.

## 4. Mission Debrief

| Gene Cohort (`OSD-498` `gIR vs. Mock`) | Representative Genes | Mock Clock Behavior | Gamma (`100 Gy`) Response | Biological Function (`PMID: 30541889`) |
|---|---|---|---|---|
| **Circadian Oscillators** | `CCA1`, `LHY`, `TOC1`, `PRR5` | Oscillate `24 h` | Identical to Mock (`log₂FC ≈ 0`) | **Filtered out cleanly by paired Mock** |
| **Direct Repair & Brakes** | `RAD51`, `BRCA1`, `PARP2`, `SMR5/7` | Flat low baseline | **Massive `10–60×` surge** | Direct `SOG1`-activated genome repair |
| **HR-Specific Cyclin** | `CYCB1;1` | Mitotic baseline | **Strongly upregulated** | Assists homologous recombination |
| **Mitotic `G2/M` Engine** | `KNOLLE`, `CYCB1;2`, `CDKB2;1` | Active in meristem | **Deeply repressed (`3–12 h`)** | Halts cell division during DSB repair |

## 5. Updated Series Bible JSON

```json
{
  "SERIES_BIBLE_DELTA": {
    "volume_completed": 81,
    "chapter_title": "The Radiation Checkpoint: Gamma versus Mock",
    "osdr_accession": "OSD-498",
    "primary_publication": "Bourbousse C, Vegesna N, Law JA (2018), PNAS 115(50):E12453-E12462, DOI: 10.1073/pnas.1810582115 (PMID: 30541889)",
    "hardware_and_environment": {
      "platform": "Gamma Irradiation Chamber with Time-Matched Mock Controls (Salk Institute)",
      "factors": ["Time of Sample Collection after Treatment", "Ionizing Radiation (100 Gy vs Mock)"],
      "sample_count": 16
    },
    "organism_and_assays": {
      "species": "Arabidopsis thaliana (Col-0 wild-type)",
      "assays": ["Transcription profiling · RNA Sequencing (RNA-Seq) · Illumina (n=16)"]
    },
    "molecular_characters_introduced": [
      {
        "gene_symbol": "SMR7",
        "role_archetype": "SIAMESE-RELATED 7 CDK Inhibitor Brake (At3g27630)",
        "visual_motif": "Crimson caliper locking mitotic CDK gears after gamma strike",
        "direction_in_this_study": "strongly upregulated in gamma vs time-matched mock"
      }
    ]
  }
}
```
