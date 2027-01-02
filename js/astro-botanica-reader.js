/**
 * ASTRO-BOTANICA: ZERO-G ROOTS — Flagship 90-Volume Seinen Manga Reader Controller (v3)
 * Powers the 90-Volume Showcase Grid, Live NASA OSDR Ground-Truth Verification Dossiers,
 * K-5 / 6-8 / 9-12 Adaptive Educational Briefings, Cross-Mission Interactive Gene Explorer,
 * Interactive Mission Lab Check Quizzes (with Mastery Tracking), Optional Procedural Web Audio,
 * Disjoint 4-Panel Manga Spreads, Cinema & Webtoon Scroll Modes, and Script Modal.
 */
(function () {
  "use strict";

  let AB_DATA = window.ASTRO_BOTANICA_DATA || null;
  // Capture initial deep-link hash immediately at script parse time (before other routers overwrite hash)
  const INITIAL_HASH_SNAPSHOT = window.location.hash || "";
  let activeVolNum = null; // null = Showcase Grid; number 1..90 = Open Volume
  let activePageNum = 1;
  let readerExperience = "anime"; // 'anime' | 'storyboard' (when volume.video exists)
  let readerLayout = "cinema"; // 'cinema' | 'scroll'
  let showLettering = true;
  let showDataHud = true;
  let cleanArtMode = false;

  let filterWorld = "all";
  let filterFamily = "all";
  let filterArc = "all";
  let filterIllustratedOnly = false;
  let filterAnimatedOnly = false;
  let autoPlayNextAnime = true;
  let useYoutubeEmbed = true;
  let searchQuery = "";
  let activeGeneFocus = null; // symbol string for inline cross-mission gene drawer

  const ARC_BANDS = [
    { id: 1, label: "Arc I", name: "Foundations", lo: 1, hi: 15, color: "#10b981" },
    { id: 2, label: "Arc II", name: "Deep Space Ag", lo: 16, hi: 35, color: "#38bdf8" },
    { id: 3, label: "Arc III", name: "Multi-Omics", lo: 36, hi: 50, color: "#a855f7" },
    { id: 4, label: "Arc IV", name: "Frontier", lo: 51, hi: 68, color: "#f59e0b" },
    { id: 5, label: "Arc V", name: "Chronicles", lo: 69, hi: 90, color: "#f43f5e" }
  ];

  function getArcForVol(volNum) {
    return ARC_BANDS.find((a) => volNum >= a.lo && volNum <= a.hi) || ARC_BANDS[0];
  }

  function resolveGeneMatch(query) {
    const q = (query || "").trim();
    if (!q || !AB_DATA || !AB_DATA.gene_index) return null;
    if (AB_DATA.gene_index[q]) return q;
    const lc = q.toLowerCase();
    return Object.keys(AB_DATA.gene_index).find((k) => k.toLowerCase() === lc) || null;
  }

  function renderGeneTimelineDrawer(symbol, currentVolNum, opts) {
    const options = opts || {};
    const geneIdx = (AB_DATA && AB_DATA.gene_index) || {};
    const entries = geneIdx[symbol];
    if (!entries || !entries.length) return "";

    const sorted = entries.slice().sort((a, b) => a.volume - b.volume);
    const counts = { up: 0, down: 0, dual: 0, neutral: 0 };
    sorted.forEach((e) => {
      const d = (e.direction || "neutral").toLowerCase();
      if (d === "up") counts.up += 1;
      else if (d === "down") counts.down += 1;
      else if (d === "dual") counts.dual += 1;
      else counts.neutral += 1;
    });

    const total = sorted.length;
    const dirMeta = {
      up: { label: "↑ Up", cls: "dir-up" },
      down: { label: "↓ Down", cls: "dir-down" },
      dual: { label: "⇄ Dual", cls: "dir-dual" },
      neutral: { label: "• Tracked", cls: "dir-neutral" }
    };

    const pct = (n) => ((n / total) * 100).toFixed(1);
    const barSegments = ["up", "down", "dual", "neutral"]
      .filter((k) => counts[k] > 0)
      .map(
        (k) =>
          `<div class="ab-gt-seg ${dirMeta[k].cls}" style="width:${pct(counts[k])}%" title="${dirMeta[k].label}: ${counts[k]} mission${counts[k] === 1 ? "" : "s"}"></div>`
      )
      .join("");

    const arcBgHtml = ARC_BANDS.map((a) => {
      const left = (((a.lo - 1) / 90) * 100).toFixed(2);
      const width = (((a.hi - a.lo + 1) / 90) * 100).toFixed(2);
      return `<div class="ab-gt-arc-band" style="left:${left}%;width:${width}%;--arc-col:${a.color}"><span>${a.label}</span></div>`;
    }).join("");

    const nodeTicksHtml = sorted
      .map((e) => {
        const dKey = dirMeta[e.direction] ? e.direction : "neutral";
        const leftPct = (((e.volume - 0.5) / 90) * 100).toFixed(2);
        const isCurr = currentVolNum && e.volume === currentVolNum;
        return `<button type="button" class="ab-gt-node ${dirMeta[dKey].cls} ${isCurr ? "is-current" : ""}" style="left:${leftPct}%" data-ab-jump-vol="${e.volume}" title="Vol. ${String(e.volume).padStart(2, "0")} (${esc(e.accession)}): ${esc(e.title)} — ${dirMeta[dKey].label}" aria-label="Open Volume ${e.volume} ${esc(e.accession)} (${dirMeta[dKey].label})"></button>`;
      })
      .join("");

    const cardsHtml = sorted
      .map((entry) => {
        const dKey = dirMeta[entry.direction] ? entry.direction : "neutral";
        const arc = getArcForVol(entry.volume);
        const isCurr = currentVolNum && entry.volume === currentVolNum;
        return `
          <button type="button" class="ab-xref-item ${isCurr ? "current" : ""}" data-ab-jump-vol="${entry.volume}">
            <div class="ab-xref-top-row">
              <span class="ab-xref-vol" style="color:${arc.color}">VOL ${String(entry.volume).padStart(2, "0")} · ${esc(entry.accession)}</span>
              <span class="ab-gt-dir-pill ${dirMeta[dKey].cls}">${dirMeta[dKey].label}</span>
            </div>
            <strong>${esc(entry.title)}</strong>
            <span class="ab-xref-meta">${arc.label} · ${esc(entry.world)} · ${esc(entry.role)}</span>
          </button>
        `;
      })
      .join("");

    const closeBtnId = options.closeBtnId || "btn-ab-close-xref";
    const closeLabel = options.closeLabel || "✕ Close";

    return `
      <div class="ab-xref-drawer ab-gene-network-drawer" role="region" aria-label="Cross-mission gene network for ${esc(symbol)}">
        <div class="ab-xref-head">
          <div class="ab-gt-title-group">
            <span class="ab-gt-heading">🧬 Cross-Mission Gene Tracker: <strong>${esc(symbol)}</strong></span>
            <span class="ab-gt-count-pill">${total} NASA OSDR Mission${total === 1 ? "" : "s"}</span>
            ${counts.up ? `<span class="ab-gt-dir-pill dir-up">↑ ${counts.up} Up</span>` : ""}
            ${counts.down ? `<span class="ab-gt-dir-pill dir-down">↓ ${counts.down} Down</span>` : ""}
            ${counts.dual ? `<span class="ab-gt-dir-pill dir-dual">⇄ ${counts.dual} Dual</span>` : ""}
            ${counts.neutral ? `<span class="ab-gt-dir-pill dir-neutral">• ${counts.neutral} Tracked</span>` : ""}
          </div>
          <button type="button" class="ab-tool-btn" id="${closeBtnId}">${esc(closeLabel)}</button>
        </div>

        <div class="ab-gt-timeline-wrap">
          <div class="ab-gt-timeline-caption">
            <span>90-Volume Orbital Timeline (Vol. 01 → Vol. 90)</span>
            <span>Click any node to open that volume</span>
          </div>
          <div class="ab-gt-track">
            <div class="ab-gt-arc-bands">${arcBgHtml}</div>
            <div class="ab-gt-nodes-layer">${nodeTicksHtml}</div>
          </div>
          <div class="ab-gt-dist-bar" role="img" aria-label="Expression direction breakdown across ${total} missions">${barSegments}</div>
        </div>

        <div class="ab-xref-grid">${cardsHtml}</div>
      </div>
    `;
  }

  // Quiz session answers: { "vol:qIdx": chosenOptionIdx }
  const quizAnswers = {};
  const MASTERY_KEY = "cose_ab_mastered_vols_v1";

  function loadMasteredSet() {
    try {
      const raw = localStorage.getItem(MASTERY_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      return new Set(Array.isArray(arr) ? arr.map(Number) : []);
    } catch (_) {
      return new Set();
    }
  }

  function saveMasteredVol(volNum) {
    const s = loadMasteredSet();
    s.add(Number(volNum));
    try {
      localStorage.setItem(MASTERY_KEY, JSON.stringify(Array.from(s)));
    } catch (_) {}
    return s;
  }

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getLevel() {
    if (window.CoSEReader && typeof window.CoSEReader.getCurrentLevel === "function") {
      return window.CoSEReader.getCurrentLevel();
    }
    return "ms";
  }

  function playSfx(kind) {
    if (window.AstroBotanicaAudio && typeof window.AstroBotanicaAudio.play === "function") {
      window.AstroBotanicaAudio.play(kind);
    }
  }

  function renderCoverVisual(volume) {
    if (volume.cover && volume.cover.has_raster) {
      return `<img src="${esc(volume.cover.path)}" alt="${esc(volume.title)} cover illustration" class="ab-cover-img" width="${volume.cover.width || 900}" height="${volume.cover.height || 1200}" loading="lazy" decoding="async">`;
    }
    if (window.AstroBotanicaArtStudio && typeof window.AstroBotanicaArtStudio.renderMangaCover === "function") {
      return window.AstroBotanicaArtStudio.renderMangaCover(volume);
    }
    return `<div class="ab-cover-fallback"><h3>Vol. ${volume.volume}</h3><p>${esc(volume.title)}</p></div>`;
  }

  const SPEAKER_ROLE_COLORS = {
    scientist: "#0f7f9f",
    astronaut: "#dc2626",
    gene: "#7c3aed",
    plant: "#15803d"
  };

  const LAYOUT_BADGE_LABELS = {
    splash: "🎬 Widescreen Splash",
    "split-2": "🗾 2-Panel Duel",
    "manga-3-wide": "🗾 3-Panel Cinema",
    "manga-3-tall": "🗾 3-Panel Hero",
    infographic: "📊 OSDR Infographic"
  };

  function renderSpreadVisual(volume, page) {
    if (page.art && page.art.has_raster && page.art.path) {
      return `<img src="${esc(page.art.path)}" alt="${esc(volume.title)} — Page ${esc(page.page_label)}: ${esc(page.page_title || page.act || "")}" class="ab-spread-img" width="${page.art.width || 1400}" height="${page.art.height || 788}" loading="lazy" decoding="async">`;
    }
    if (window.AstroBotanicaArtStudio && typeof window.AstroBotanicaArtStudio.renderMangaPageSpread === "function") {
      return window.AstroBotanicaArtStudio.renderMangaPageSpread(volume, page);
    }
    return `<div class="ab-spread-fallback"><h4>Page ${esc(page.page_label)}</h4></div>`;
  }

  function renderActVisual(volume, actObj) {
    if (actObj && actObj.art && actObj.art.has_raster && actObj.art.path) {
      return `<img src="${esc(actObj.art.path)}" alt="${esc(volume.title)} — ${esc(actObj.title)}" class="ab-act-img" width="1400" height="788" loading="lazy" decoding="async">`;
    }
    if (window.AstroBotanicaArtStudio && typeof window.AstroBotanicaArtStudio.renderActKeyArt === "function") {
      return window.AstroBotanicaArtStudio.renderActKeyArt(volume, actObj);
    }
    return "";
  }

  function renderActsTriptych(volume, activeActNum) {
    const acts = volume.acts || [];
    if (!acts.length) return "";
    const cards = acts
      .map((a) => {
        const isCurrent = a.act_num === activeActNum;
        const syms = (a.cast_symbols || [])
          .slice(0, 2)
          .map((s) => `<span class="ab-act-sym">${esc(s)}</span>`)
          .join("");
        return `
          <button type="button" class="ab-act-card ${isCurrent ? "active" : ""}" data-ab-jump-act-page="${a.start_page_index || 1}" title="Jump to ${esc(a.title)} (Page ${esc(a.page_range)})">
            <div class="ab-act-art-wrap">
              ${renderActVisual(volume, a)}
              <span class="ab-act-pill">${esc(a.label)} · P${esc(a.page_range)}</span>
            </div>
            <div class="ab-act-card-body">
              <strong>${esc(a.title)}</strong>
              <p>${esc(a.summary || "")}</p>
              <div class="ab-act-card-foot">
                <div class="ab-act-syms">${syms}</div>
                <span class="ab-act-jump-cta">${isCurrent ? "● Reading Now" : "Jump to Act →"}</span>
              </div>
            </div>
          </button>
        `;
      })
      .join("");

    return `
      <section class="ab-acts-triptych" aria-label="3-Act Illustrated Story Overview">
        <div class="ab-acts-triptych-head">
          <h3>🎭 3-Act Illustrated Story Architecture · Vol. ${String(volume.volume).padStart(2, "0")} (${esc(volume.accession)})</h3>
          <span>Click any Act illustration to jump directly to its opening spread</span>
        </div>
        <div class="ab-acts-triptych-grid">${cards}</div>
      </section>
    `;
  }

  function renderActFrontispiece(volume, actObj) {
    if (!actObj) return "";
    const syms = (actObj.cast_symbols || [])
      .map((s) => `<span class="ab-hud-pill">🧬 ${esc(s)}</span>`)
      .join("");
    return `
      <section class="ab-act-frontispiece" aria-label="${esc(actObj.title)} Chapter Frontispiece">
        <div class="ab-act-front-bar">
          <span class="ab-page-act-tag">${esc(actObj.label)} CHAPTER FRONTISPIECE</span>
          <strong>${esc(actObj.title)} (Pages ${esc(actObj.page_range)})</strong>
        </div>
        <div class="ab-act-front-art">${renderActVisual(volume, actObj)}</div>
        <div class="ab-act-front-caption">
          <p>${esc(actObj.summary || "")}</p>
          <div class="ab-act-front-syms">${syms}</div>
        </div>
      </section>
    `;
  }

  function shortActLabel(actStr, actNum) {
    if (actNum === 3 || /act\s+iii/i.test(actStr || "")) return "Act III";
    if (actNum === 2 || /act\s+ii/i.test(actStr || "")) return "Act II";
    return "Act I";
  }

  function getFilteredVolumes() {
    if (!AB_DATA || !AB_DATA.volumes) return [];
    return AB_DATA.volumes.filter((v) => {
      if (filterIllustratedOnly && !(v.cover && v.cover.has_raster)) return false;
      if (filterWorld !== "all" && v.world !== filterWorld) return false;
      if (filterFamily !== "all" && !v.plant_family.toLowerCase().includes(filterFamily.toLowerCase())) return false;
      if (filterArc !== "all") {
        if (filterArc === "1-15" && (v.volume < 1 || v.volume > 15)) return false;
        if (filterArc === "16-35" && (v.volume < 16 || v.volume > 35)) return false;
        if (filterArc === "36-50" && (v.volume < 36 || v.volume > 50)) return false;
        if (filterArc === "51-68" && (v.volume < 51 || v.volume > 68)) return false;
        if (filterArc === "69-90" && (v.volume < 69 || v.volume > 90)) return false;
      }
      if (filterAnimatedOnly && !(v.video && v.video.path)) return false;
      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        const castText = (v.molecular_cast || []).map((c) => `${c.symbol} ${c.name} ${c.role}`).join(" ");
        const factorsText = (v.factors || []).join(" ");
        const haystack = [
          v.title,
          v.official_title,
          v.accession,
          v.organism,
          v.plant_family,
          v.study_domain,
          v.hardware,
          v.hardware_short,
          v.publication,
          castText,
          factorsText,
          `vol ${v.volume}`,
          `volume ${v.volume}`
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }

  function renderShowcase(root) {
    const filtered = getFilteredVolumes();
    const allVols = AB_DATA.volumes || [];
    const rasterCount = allVols.filter((v) => v.cover && v.cover.has_raster).length;
    const rasterPageCount = AB_DATA.raster_page_count || 0;
    const rasterActCount = AB_DATA.raster_act_count || allVols.reduce((sum, v) => sum + (v.raster_act_count || 0), 0);
    const verifiedCount = AB_DATA.osdr_verified_count || 88;
    const totalSamples = AB_DATA.total_samples_verified || 3787;
    const masteredSet = loadMasteredSet();

    const arcPacks = [
      { id: "arc1", label: "Arc I · Foundations", range: [1, 15], color: "#10b981", base: "docs/astro-botanica/classroom_packs/AstroBotanica_Arc1_Foundations_Vols01-15" },
      { id: "arc2", label: "Arc II · Deep Space Ag", range: [16, 35], color: "#38bdf8", base: "docs/astro-botanica/classroom_packs/AstroBotanica_Arc2_DeepSpaceAg_Vols16-35" },
      { id: "arc3", label: "Arc III · Multi-Omics", range: [36, 50], color: "#a855f7", base: "docs/astro-botanica/classroom_packs/AstroBotanica_Arc3_MultiOmics_Vols36-50" },
      { id: "arc4", label: "Arc IV · Frontier", range: [51, 68], color: "#f59e0b", base: "docs/astro-botanica/classroom_packs/AstroBotanica_Arc4_Frontier_Vols51-68" },
      { id: "arc5", label: "Arc V · Chronicles", range: [69, 90], color: "#f43f5e", base: "docs/astro-botanica/classroom_packs/AstroBotanica_Arc5_SpecialChronicles_Vols69-90" }
    ];

    const arcPacksHtml = arcPacks
      .map((ap) => {
        const subset = allVols.filter((v) => v.volume >= ap.range[0] && v.volume <= ap.range[1]);
        const covDone = subset.filter((v) => v.cover && v.cover.has_raster).length;
        const actDone = subset.reduce((s, v) => s + (v.raster_act_count || 0), 0);
        const actTot = subset.length * 3;
        return `
          <div class="ab-pack-card" style="--arc-col:${ap.color}">
            <div class="ab-pack-meta">
              <span class="ab-pack-title">${ap.label}</span>
              <span class="ab-pack-range">Vols ${String(ap.range[0]).padStart(2, "0")}–${String(ap.range[1]).padStart(2, "0")}</span>
            </div>
            <div class="ab-pack-badges">
              <span class="ab-pack-badge ab-pack-done">🎨 ${covDone}/${subset.length} Covers</span>
              <span class="ab-pack-badge ${actDone === actTot ? "ab-pack-done" : ""}">🎬 ${actDone}/${actTot} Acts</span>
            </div>
            <div class="ab-pack-actions">
              <a class="ab-pack-btn ab-pack-pdf" href="${ap.base}.pdf" target="_blank" rel="noopener">📄 PDF</a>
              <a class="ab-pack-btn ab-pack-html" href="${ap.base}.html" target="_blank" rel="noopener">🌐 HTML</a>
            </div>
          </div>
        `;
      })
      .join("");

    const worldEmoji = {
      ISS: "🛰️",
      Moon: "🌙",
      Mars: "🪐",
      "Polar Analog": "❄️",
      Suborbital: "🚀",
      "Ground Analog": "🔬"
    };

    const cardsHtml = filtered
      .map((v) => {
        const wEmoji = worldEmoji[v.world] || "🌌";
        const isMastered = masteredSet.has(v.volume);
        const castBadges = (v.molecular_cast || [])
          .slice(0, 3)
          .map((c) => {
            const dotCls = c.direction === "up" ? "up" : c.direction === "down" ? "down" : "neutral";
            return `<button type="button" class="ab-gene-pill ab-gene-${dotCls} ab-gene-clickable" data-ab-gene-search="${esc(c.symbol)}" title="Filter all NASA OSDR volumes featuring ${esc(c.symbol)}">${esc(c.symbol)}</button>`;
          })
          .join("");

        return `
          <article class="ab-cover-card ${v.cover && v.cover.has_raster ? "ab-card-featured" : ""}" data-open-volume="${v.volume}">
            <div class="ab-cover-art-wrap">
              ${renderCoverVisual(v)}
              <div class="ab-cover-masthead">
                <div class="ab-corner-box">
                  <span class="ab-corner-vol">VOL</span>
                  <span class="ab-corner-num">${String(v.volume).padStart(2, "0")}</span>
                </div>
                <div class="ab-cover-title-stack">
                  <span class="ab-cover-accession">${esc(v.accession)} · ${esc(v.study_domain || "Space Botany")}</span>
                  <h3 class="ab-cover-title">${esc(v.title)}</h3>
                </div>
              </div>
              <div class="ab-cover-bottom-bar">
                <span class="ab-style-ribbon">🌱 ${esc(v.plant_family.split("(")[0].trim())}</span>
                ${
                  v.video && v.video.path
                    ? `<span class="ab-art-badge ab-badge-anime">🎬 ANIME SHORT</span>`
                    : isMastered
                    ? `<span class="ab-art-badge ab-badge-mastered">🏆 MASTERED</span>`
                    : v.cover && v.cover.has_raster
                    ? `<span class="ab-art-badge ab-badge-illustrated">✨ TANKŌBON COVER</span>`
                    : `<span class="ab-art-badge">📐 VECTOR STUDIO</span>`
                }
              </div>
            </div>
            <div class="ab-cover-body">
              <div class="ab-meta-chips">
                <span class="ab-chip">${wEmoji} ${esc(v.world)}</span>
                <span class="ab-chip">🔬 ${esc(v.hardware_short || v.hardware.slice(0, 32))}</span>
                ${
                  v.osdr_verified === "live"
                    ? `<span class="ab-chip ab-chip-verified" title="Verified against Live NASA OSDR REST API${v.sample_count ? ` (${v.sample_count} biological samples)` : ""}">✅ OSDR${v.sample_count ? ` · n=${v.sample_count}` : ""}</span>`
                    : `<span class="ab-chip">📚 Archive</span>`
                }
                <a class="ab-chip ab-chip-link" href="${esc(v.osdr_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">🔗 Study ↗</a>
              </div>
              ${castBadges ? `<div class="ab-card-genes"><span class="ab-card-genes-label">Key Cast:</span> ${castBadges}</div>` : ""}
              <p class="ab-hardware-note"><strong>Organism:</strong> ${esc(v.organism_short || v.organism.slice(0, 56))}</p>
              <p class="ab-pub-preview">${esc((v.edu && v.edu.k5_mystery) || v.official_title || v.publication.slice(0, 120))}</p>
              <div class="ab-cover-cta">
                <button class="btn-ab-launch" type="button" data-open-volume-btn="${v.volume}">📖 Read Manga Spreads →</button>
                <button class="btn-ab-script-preview" type="button" data-open-script-btn="${v.volume}" title="View Dramatis Personae &amp; 32-Page Script">📜 Script</button>
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    root.innerHTML = `
      <section class="ab-showcase-banner">
        <div class="ab-banner-content">
          <p class="ab-banner-eyebrow">🌱 Flagship Seinen Manga Series · Live NASA OSDR Verified Plant Biology Archive</p>
          <h2 class="ab-banner-title">AstroBotanical GeneLab Graphical Catalogue <span class="ab-jp-sub">(宇宙植物学 · 根の無重力)</span></h2>
          <p class="ab-banner-lede">
            Synthesizing all <strong>90 NASA OSDR space plant biology studies</strong> (<strong>${verifiedCount}/90 verified live via NASA OSDR REST API</strong> covering <strong>${totalSamples.toLocaleString()} biological samples</strong>) into <strong>2,880 pages of interactive seinen manga</strong>.
            Explore real differential gene expression ledgers, clickable cross-mission molecular cast rosters, K–12 / Researcher adaptive briefings, and interactive lab-check quizzes.
          </p>
          <div class="ab-banner-stats">
            <span class="ab-stat-pill ab-stat-highlight">✅ ${verifiedCount}/90 NASA OSDR API Verified</span>
            <span class="ab-stat-pill">🧪 ${totalSamples.toLocaleString()} Verified Biological Samples</span>
            <span class="ab-stat-pill">✨ ${rasterCount}/90 AI Tankōbon Covers${rasterPageCount ? ` + ${rasterPageCount} AI Splash Plates` : ""}</span>
            <span class="ab-stat-pill">🎭 ${rasterActCount}/270 AI Act Plates (90 × 3)</span>
            <span class="ab-stat-pill">🎬 2,713 Multi-Layout Comic Pages</span>
            <span class="ab-stat-pill">🧬 ${Object.keys(AB_DATA.gene_index || {}).length} Indexed Molecular Actors</span>
            <span class="ab-stat-pill ab-stat-mastery">🏆 ${masteredSet.size} / 90 Missions Mastered</span>
          </div>
        </div>
      </section>

      <section class="ab-packs-hub" aria-label="Classroom Arc Curriculum Packs and Master Collector Wall Poster">
        <div class="ab-packs-hub-head">
          <div>
            <h3>📚 Printable Classroom Arc Packs &amp; 90-Volume Collector Wall Poster</h3>
            <p>Download illustrated US Letter Educator Packs (OSDR dossiers, K–12 guides, student quizzes &amp; answer keys) or print the full 18&quot;×24&quot; 90-cover gallery poster.</p>
          </div>
          <a class="ab-poster-cta" href="exports/pdf/AstroBotanical_GeneLab_90_Volume_Wall_Poster.pdf" target="_blank" rel="noopener">
            🖼️ Download 90-Vol Wall Poster PDF (18&quot;×24&quot;)
          </a>
        </div>
        <div class="ab-packs-grid">${arcPacksHtml}</div>
      </section>

      <div class="ab-filter-deck" aria-label="Filter AstroBotanical GeneLab Graphical Catalogue Volumes">
        <!-- Search Row -->
        <div class="ab-search-row">
          <div class="ab-search-box">
            <span class="ab-search-icon">🔍</span>
            <input id="ab-search-input" type="search" placeholder="Search 90 volumes by accession (OSD-7, OSD-416), gene (HY5, SOG1, MET1, RAD51), hardware (Veggie, APH), or plant..." value="${esc(searchQuery)}" aria-label="Search AstroBotanical GeneLab Graphical Catalogue manga volumes">
          </div>
          <button id="ab-illustrated-toggle" class="ab-tool-btn ${filterIllustratedOnly ? "active" : ""}" type="button">✨ Illustrated Covers (${rasterCount})</button>
          <button id="ab-reset-filters-btn" class="ab-tool-btn" type="button">↺ Reset</button>
        </div>

        <!-- World / Destination Filter -->
        <div class="ab-filter-row">
          <span class="ab-filter-label">Environment:</span>
          <button class="ab-pill ${filterWorld === "all" ? "active" : ""}" data-ab-world="all">🌌 All Worlds (90)</button>
          <button class="ab-pill ${filterWorld === "ISS" ? "active" : ""}" data-ab-world="ISS">🛰️ ISS / LEO</button>
          <button class="ab-pill ${filterWorld === "Moon" ? "active" : ""}" data-ab-world="Moon">🌙 Moon (Apollo)</button>
          <button class="ab-pill ${filterWorld === "Mars" ? "active" : ""}" data-ab-world="Mars">🪐 Mars Simulants</button>
          <button class="ab-pill ${filterWorld === "Polar Analog" ? "active" : ""}" data-ab-world="Polar Analog">❄️ EDEN ISS Polar</button>
          <button class="ab-pill ${filterWorld === "Suborbital" ? "active" : ""}" data-ab-world="Suborbital">🚀 Suborbital</button>
          <button class="ab-pill ${filterWorld === "Ground Analog" ? "active" : ""}" data-ab-world="Ground Analog">🔬 Ground &amp; Radiation</button>
        </div>

        <!-- Plant Family Filter -->
        <div class="ab-filter-row">
          <span class="ab-filter-label">Plant Family:</span>
          <button class="ab-pill ${filterFamily === "all" ? "active" : ""}" data-ab-family="all">🌿 All Taxa</button>
          <button class="ab-pill ${filterFamily === "Brassicaceae" ? "active" : ""}" data-ab-family="Brassicaceae">🥬 Brassicaceae</button>
          <button class="ab-pill ${filterFamily === "Asteraceae" ? "active" : ""}" data-ab-family="Asteraceae">🥗 Asteraceae (Lettuce)</button>
          <button class="ab-pill ${filterFamily === "Solanaceae" ? "active" : ""}" data-ab-family="Solanaceae">🍅 Solanaceae</button>
          <button class="ab-pill ${filterFamily === "Poaceae" ? "active" : ""}" data-ab-family="Poaceae">🌾 Poaceae (Cereals)</button>
          <button class="ab-pill ${filterFamily === "Fabaceae" ? "active" : ""}" data-ab-family="Fabaceae">🫘 Fabaceae</button>
          <button class="ab-pill ${filterFamily === "Bryophytes" ? "active" : ""}" data-ab-family="Bryophytes">🌿 Bryophytes</button>
        </div>

        <!-- Story Arc Filter -->
        <div class="ab-filter-row">
          <span class="ab-filter-label">Chronology:</span>
          <button class="ab-pill ${filterArc === "all" ? "active" : ""}" data-ab-arc="all">📚 All 90 Volumes</button>
          <button class="ab-pill ${filterArc === "1-15" ? "active" : ""}" data-ab-arc="1-15">Arc I: Foundations (01–15)</button>
          <button class="ab-pill ${filterArc === "16-35" ? "active" : ""}" data-ab-arc="16-35">Arc II: Deep Space Ag (16–35)</button>
          <button class="ab-pill ${filterArc === "36-50" ? "active" : ""}" data-ab-arc="36-50">Arc III: Multi-Omics (36–50)</button>
          <button class="ab-pill ${filterArc === "51-68" ? "active" : ""}" data-ab-arc="51-68">Arc IV: Frontier &amp; Climax (51–68)</button>
          <button class="ab-pill ${filterArc === "69-90" ? "active" : ""}" data-ab-arc="69-90">🌟 Special Chronicles (69–90)</button>
          <button class="ab-pill ab-pill-anime ${filterAnimatedOnly ? "active" : ""}" id="ab-animated-toggle" type="button">🎬 Animated Episodes (${AB_DATA.animated_episode_count || 0}/90)</button>
        </div>
      </div>

      <div class="ab-results-bar">
        <span>Showing <strong>${filtered.length}</strong> of <strong>${(AB_DATA.volumes || []).length}</strong> NASA OSDR Manga Volumes${searchQuery ? ` matching “<strong>${esc(searchQuery)}</strong>”` : ""}</span>
        <span class="ab-results-hint">Tip: Click any gene pill (e.g. HY5, MET1, RAD51) to open its 90-volume timeline</span>
      </div>

      ${
        (() => {
          const matchedGene = resolveGeneMatch(searchQuery);
          return matchedGene
            ? renderGeneTimelineDrawer(matchedGene, null, {
                closeBtnId: "btn-ab-close-shelf-gene",
                closeLabel: "✕ Clear Gene Filter"
              })
            : "";
        })()
      }

      ${
        filtered.length
          ? `<div class="ab-covers-grid">${cardsHtml}</div>`
          : `<div class="ab-empty-state"><h3>No manga volumes match that filter query</h3><p>Try searching for a different gene (e.g. HY5, SOG1, MET1, RAD51), accession, or click Reset above.</p></div>`
      }
    `;

    // Wire Showcase Events
    const searchEl = root.querySelector("#ab-search-input");
    if (searchEl) {
      searchEl.addEventListener("input", (e) => {
        searchQuery = (e.target.value || "").trim();
        const cursorPos = e.target.selectionStart;
        render();
        const nextInput = document.getElementById("ab-search-input");
        if (nextInput) {
          nextInput.focus();
          if (typeof cursorPos === "number") nextInput.setSelectionRange(cursorPos, cursorPos);
        }
      });
    }

    root.querySelector("#ab-illustrated-toggle")?.addEventListener("click", () => {
      filterIllustratedOnly = !filterIllustratedOnly;
      playSfx("click");
      render();
    });

    root.querySelector("#ab-animated-toggle")?.addEventListener("click", () => {
      filterAnimatedOnly = !filterAnimatedOnly;
      playSfx("click");
      render();
    });

    root.querySelector("#ab-reset-filters-btn")?.addEventListener("click", () => {
      filterWorld = "all";
      filterFamily = "all";
      filterArc = "all";
      filterIllustratedOnly = false;
      filterAnimatedOnly = false;
      searchQuery = "";
      playSfx("click");
      render();
    });

    root.querySelectorAll("[data-ab-gene-search]").forEach((btn) =>
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        searchQuery = btn.getAttribute("data-ab-gene-search") || "";
        filterWorld = "all";
        filterFamily = "all";
        filterArc = "all";
        filterIllustratedOnly = false;
        playSfx("telemetry");
        render();
      })
    );

    const closeShelfGeneBtn = root.querySelector("#btn-ab-close-shelf-gene");
    if (closeShelfGeneBtn) {
      closeShelfGeneBtn.addEventListener("click", () => {
        searchQuery = "";
        playSfx("click");
        render();
      });
    }

    root.querySelectorAll(".ab-gene-network-drawer [data-ab-jump-vol]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const target = parseInt(btn.getAttribute("data-ab-jump-vol"), 10);
        if (!Number.isNaN(target)) {
          playSfx("page");
          openVolume(target, 1);
        }
      })
    );

    root.querySelectorAll("[data-ab-world]").forEach((b) =>
      b.addEventListener("click", () => {
        filterWorld = b.getAttribute("data-ab-world");
        playSfx("click");
        render();
      })
    );
    root.querySelectorAll("[data-ab-family]").forEach((b) =>
      b.addEventListener("click", () => {
        filterFamily = b.getAttribute("data-ab-family");
        playSfx("click");
        render();
      })
    );
    root.querySelectorAll("[data-ab-arc]").forEach((b) =>
      b.addEventListener("click", () => {
        filterArc = b.getAttribute("data-ab-arc");
        playSfx("click");
        render();
      })
    );

    root.querySelectorAll("[data-open-volume]").forEach((card) =>
      card.addEventListener("click", () => {
        playSfx("page");
        openVolume(Number(card.getAttribute("data-open-volume")), 1);
      })
    );

    root.querySelectorAll("[data-open-script-btn]").forEach((btn) =>
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const vNum = Number(btn.getAttribute("data-open-script-btn"));
        openVolume(vNum, 1);
        setTimeout(() => openScriptDialog(), 60);
      })
    );
  }

  function renderEduBriefingCard(volume) {
    const lvl = getLevel();
    const edu = volume.edu || {};
    if (lvl === "k5") {
      return `
        <section class="ab-edu-briefing ab-edu-k5" aria-label="K-5 Explorer Mission Briefing">
          <div class="ab-edu-badge">🌱 K–5 SPACE EXPLORER GUIDE</div>
          <div class="ab-edu-grid">
            <div class="ab-edu-col">
              <h4>🔍 The Space Mystery</h4>
              <p>${esc(edu.k5_mystery || `How does ${volume.organism_short || "this plant"} grow in space?`)}</p>
            </div>
            <div class="ab-edu-col">
              <h4>💡 What NASA Scientists Discovered</h4>
              <p>${esc(edu.k5_discovery || "Plants reorganize their internal genes and roots to survive weightlessness and cosmic stress!")}</p>
            </div>
          </div>
        </section>
      `;
    }
    if (lvl === "hs") {
      const assaysTxt = (volume.assays || []).length ? volume.assays.join(" · ") : "Multi-Omics Transcriptomics & Phenotyping";
      const factorsTxt = (volume.factors || []).length ? volume.factors.join(", ") : "Spaceflight vs Ground Control";
      return `
        <section class="ab-edu-briefing ab-edu-hs" aria-label="9-12 and Researcher Briefing">
          <div class="ab-edu-badge">🚀 9–12 + RESEARCHER MULTI-OMICS PROTOCOL</div>
          <div class="ab-edu-grid">
            <div class="ab-edu-col">
              <h4>🧬 Verified NASA OSDR Assay &amp; Factors${volume.sample_count ? ` (n = ${volume.sample_count} samples)` : ""}</h4>
              <p><strong>Assays:</strong> ${esc(assaysTxt)}<br><strong>Experimental Factors:</strong> ${esc(factorsTxt)}</p>
            </div>
            <div class="ab-edu-col">
              <h4>📊 Official Study Scope (${esc(volume.study_domain || "Spaceflight Biology")})</h4>
              <p>${esc(volume.official_title || edu.ms_mechanism || volume.publication)}</p>
            </div>
          </div>
        </section>
      `;
    }
    return `
      <section class="ab-edu-briefing ab-edu-ms" aria-label="Middle School Investigator Briefing">
        <div class="ab-edu-badge">🔬 6–8 MISSION INVESTIGATOR BRIEFING</div>
        <div class="ab-edu-grid">
          <div class="ab-edu-col">
            <h4>🛰️ How the Experiment Worked</h4>
            <p>${esc(edu.ms_experiment || `NASA OSDR study ${volume.accession} tested ${volume.organism_short || "plants"} inside ${volume.hardware_short || "flight hardware"}.`)}</p>
          </div>
          <div class="ab-edu-col">
            <h4>⚡ Cause &amp; Cellular Mechanism</h4>
            <p>${esc(edu.ms_mechanism || "Comparing flight samples against terrestrial ground controls reveals how plant cells sense and adapt to space.")}</p>
          </div>
        </div>
      </section>
    `;
  }

  function renderVerifiedOsdrDossier(volume) {
    const isLive = volume.osdr_verified === "live";
    const factors = (volume.factors || []).map((f) => `<span class="ab-dossier-tag">${esc(f)}</span>`).join("");
    const assays = (volume.assays || []).map((a) => `<span class="ab-dossier-tag ab-dossier-assay">${esc(a)}</span>`).join("");
    const pis = (volume.principal_investigators || []).join(", ");
    const pubs = (volume.verified_publications || [])
      .slice(0, 3)
      .map((p) => {
        const links = [];
        if (p.pubmed_url) links.push(`<a href="${esc(p.pubmed_url)}" target="_blank" rel="noopener">PubMed ${esc(p.pmid)} ↗</a>`);
        if (p.doi_url) links.push(`<a href="${esc(p.doi_url)}" target="_blank" rel="noopener">DOI ↗</a>`);
        return `
          <li>
            <strong>${esc(p.title)}</strong>
            ${p.authors ? `<span class="ab-pub-authors"> — ${esc(p.authors.slice(0, 140))}${p.authors.length > 140 ? "…" : ""}</span>` : ""}
            ${links.length ? ` <span class="ab-pub-links">[${links.join(" · ")}]</span>` : ""}
          </li>
        `;
      })
      .join("");

    return `
      <section class="ab-osdr-dossier" aria-label="Verified NASA OSDR Ground-Truth Study Dossier">
        <div class="ab-dossier-head">
          <span class="ab-verified-pill ${isLive ? "is-live" : "is-archive"}">
            ${isLive ? "✅ VERIFIED VIA LIVE NASA OSDR API" : "📚 VERIFIED INTERNATIONAL SPACEFLIGHT ARCHIVE"}
          </span>
          <div class="ab-dossier-meta-right">
            ${volume.sample_count ? `<span class="ab-dossier-stat">🧪 <strong>${volume.sample_count}</strong> Biological Samples</span>` : ""}
            ${volume.study_doi ? `<span class="ab-dossier-stat">🏷️ Study DOI: <code>${esc(volume.study_doi)}</code></span>` : ""}
            <a class="ab-dossier-link" href="${esc(volume.osdr_url)}" target="_blank" rel="noopener">Open Raw Data on NASA OSDR ↗</a>
          </div>
        </div>

        <h4 class="ab-dossier-title">${esc(volume.official_title || volume.title)}</h4>
        ${volume.official_description ? `<p class="ab-dossier-desc">${esc(volume.official_description)}</p>` : ""}

        <div class="ab-dossier-rows">
          ${factors ? `<div class="ab-dossier-row"><span class="ab-dossier-label">Experimental Factors:</span> <div class="ab-dossier-tags">${factors}</div></div>` : ""}
          ${assays ? `<div class="ab-dossier-row"><span class="ab-dossier-label">Verified Assays:</span> <div class="ab-dossier-tags">${assays}</div></div>` : ""}
          ${pis ? `<div class="ab-dossier-row"><span class="ab-dossier-label">Principal Investigators:</span> <span class="ab-dossier-text">${esc(pis)}</span></div>` : ""}
        </div>

        ${
          pubs
            ? `<div class="ab-dossier-pubs"><span class="ab-dossier-label">Verified Peer-Reviewed Publications (NASA OSDR):</span><ul>${pubs}</ul></div>`
            : ""
        }
      </section>
    `;
  }

  function renderMolecularCastStrip(volume) {
    const cast = volume.molecular_cast || [];
    if (!cast.length) return "";
    const geneIdx = AB_DATA.gene_index || {};

    const cards = cast
      .slice(0, 6)
      .map((c) => {
        const dirLabel =
          c.direction === "up"
            ? "▲ Activated / Up"
            : c.direction === "down"
            ? "▼ Repressed / Sensitive"
            : c.direction === "dual"
            ? "◈ Dual / Remodeled"
            : "• Key Actor";
        const appearances = geneIdx[c.symbol] || [];
        const isFocused = activeGeneFocus === c.symbol;
        const crossBadge =
          appearances.length > 1
            ? `<button type="button" class="ab-cast-xref-btn ${isFocused ? "active" : ""}" data-ab-gene-focus="${esc(c.symbol)}">🔗 Compare across ${appearances.length} NASA missions ${isFocused ? "▲" : "▼"}</button>`
            : "";

        const portraitSvg =
          window.AstroBotanicaArtStudio && typeof window.AstroBotanicaArtStudio.renderCastPortraitSVG === "function"
            ? window.AstroBotanicaArtStudio.renderCastPortraitSVG(c, volume)
            : "";

        return `
          <div class="ab-cast-card ab-cast-${c.direction || "neutral"} ${isFocused ? "ab-cast-focused" : ""}">
            <div class="ab-cast-card-inner">
              ${portraitSvg ? `<div class="ab-cast-portrait-wrap">${portraitSvg}</div>` : ""}
              <div class="ab-cast-card-copy">
                <div class="ab-cast-head">
                  <span class="ab-cast-symbol">${esc(c.symbol)}</span>
                  <span class="ab-cast-dir">${dirLabel}</span>
                </div>
                <div class="ab-cast-role">${esc(c.role)}</div>
                <p class="ab-cast-desc">${esc(c.description)}</p>
                ${crossBadge}
              </div>
            </div>
          </div>
        `;
      })
      .join("");

    // Render Cross-Mission Gene Comparison Drawer if a gene is focused
    const xrefDrawer =
      activeGeneFocus && geneIdx[activeGeneFocus] && geneIdx[activeGeneFocus].length > 1
        ? renderGeneTimelineDrawer(activeGeneFocus, volume.volume, {
            closeBtnId: "btn-ab-close-xref",
            closeLabel: "✕ Close"
          })
        : "";

    return `
      <section class="ab-cast-section" aria-label="Molecular Cast and Study Characters">
        <div class="ab-cast-section-head">
          <h3>🧬 Molecular Cast &amp; Study Characters <span class="ab-cast-count">(${cast.length} grounded in ${esc(volume.accession)})</span></h3>
          <span class="ab-cast-hint">Click recurring genes to compare behavior across different spaceflight missions</span>
        </div>
        <div class="ab-cast-grid">${cards}</div>
        ${xrefDrawer}
      </section>
    `;
  }

  function renderMissionLabQuiz(volume) {
    const qs = volume.quiz || [];
    if (!qs.length) return "";
    const masteredSet = loadMasteredSet();
    const isMastered = masteredSet.has(volume.volume);

    const qHtml = qs
      .map((q, qi) => {
        const key = `${volume.volume}:${qi}`;
        const chosen = quizAnswers[key];
        const answered = typeof chosen === "number";
        const isCorrect = answered && chosen === q.answer_index;

        const optsHtml = q.options
          .map((opt, oi) => {
            let cls = "ab-quiz-opt";
            if (answered) {
              if (oi === q.answer_index) cls += " is-correct";
              else if (oi === chosen) cls += " is-wrong";
            }
            return `<button type="button" class="${cls}" data-ab-quiz-q="${qi}" data-ab-quiz-o="${oi}">${String.fromCharCode(65 + oi)}. ${esc(opt)}</button>`;
          })
          .join("");

        return `
          <div class="ab-quiz-card">
            <p class="ab-quiz-q"><strong>Q${qi + 1}.</strong> ${esc(q.question)}</p>
            <div class="ab-quiz-opts">${optsHtml}</div>
            ${
              answered
                ? `<div class="ab-quiz-feedback ${isCorrect ? "ok" : "retry"}">
                    <strong>${isCorrect ? "✅ Correct!" : "💡 Check the data:"}</strong> ${esc(q.explanation)}
                  </div>`
                : ""
            }
          </div>
        `;
      })
      .join("");

    return `
      <section class="ab-quiz-section" aria-label="Interactive Mission Lab Check Quiz">
        <div class="ab-quiz-head">
          <div>
            <h3>🧪 Mission Lab Check · Test Your Space Biology Mastery</h3>
            <p>Answer both verified NASA OSDR questions to earn your <strong>Vol. ${String(volume.volume).padStart(2, "0")} Mastery Badge</strong>.</p>
          </div>
          ${isMastered ? `<span class="ab-mastery-stamp">🏆 MISSION MASTERED</span>` : `<span class="ab-mastery-pending">🎯 2 Questions</span>`}
        </div>
        <div class="ab-quiz-grid">${qHtml}</div>
      </section>
    `;
  }

  function renderPageArticle(volume, page) {
    const capText = page.caption || "Orbital transcriptomic recording in progress.";
    const rawDialogs = page.dialogue || [];
    const vis = page.visual || {};
    const hud = page.data_hud || {};
    const hasRaster = Boolean(page.art && page.art.has_raster);
    const layoutBadge = hasRaster
      ? "🎨 AI Splash Plate"
      : LAYOUT_BADGE_LABELS[vis.layout_mode] || "🗾 Multi-Panel Spread";
    const sfxRot = typeof vis.sfx_rotate === "number" ? vis.sfx_rotate : -5;

    const bubblesHtml = rawDialogs
      .slice(0, 2)
      .map((d, i) => {
        const isObj = d && typeof d === "object";
        const speaker = isObj ? d.speaker || "Mission Specialist" : i === 0 ? "Mission Scientist" : "GeneLab Analyst";
        const text = isObj ? d.text : String(d || "");
        const role = isObj && d.role ? d.role : "scientist";
        const roleColor = SPEAKER_ROLE_COLORS[role] || "#0f7f9f";
        return `
          <div class="ab-speech-balloon" style="--speaker-color: ${roleColor}">
            <span class="ab-speaker-pill">${esc(speaker)}</span>
            <p class="ab-speech-text">“${esc(text)}”</p>
          </div>
        `;
      })
      .join("");

    const hudHeadline = hud.headline || `${volume.accession} · ${volume.study_domain || "Spaceflight Botany"}`;
    const hudEq = hud.equation || `${volume.accession}${volume.sample_count ? ` (n=${volume.sample_count})` : ""}`;
    const hudMetric = hud.metric || `${volume.world || "ISS"} vs. 1g Ground Control`;
    const hudExplanation = hud.explanation || page.summary || "Ground vs. Spaceflight validation with multi-sample biological replicates.";
    const storyboardNote =
      hud.storyboard_note ||
      (page.panels || [])
        .slice(0, 3)
        .map((pan) => `P${pan.panel_number}: ${pan.description}`)
        .join(" | ");

    return `
      <article class="ab-page-article">
        <div class="ab-page-topbar">
          <div class="ab-page-title-group">
            <span class="ab-page-act-tag">${esc(shortActLabel(page.act, page.act_num))}</span>
            <span>Page ${esc(page.page_label)} of ${volume.pages.length}${page.page_title ? ` — ${esc(page.page_title)}` : ` · ${esc(page.act || volume.title)}`}</span>
          </div>
          <div class="ab-page-topbar-right">
            <span class="ab-page-art-pill ${hasRaster ? "is-raster" : ""}">${esc(layoutBadge)}</span>
            <span class="ab-page-acc-badge">NASA OSDR: ${esc(volume.accession)}${volume.sample_count ? ` · n=${volume.sample_count}` : ""}</span>
          </div>
        </div>

        <div class="ab-spread-canvas">
          ${renderSpreadVisual(volume, page)}
          <div class="ab-lettering-layer">
            <div class="ab-top-lettering-row">
              <div class="ab-caption-box">${esc(capText)}</div>
              ${page.sfx ? `<div class="ab-sfx-stamp" style="transform: rotate(${sfxRot}deg)">${esc(page.sfx.split("(")[0].trim())}</div>` : ""}
            </div>
            ${bubblesHtml ? `<div class="ab-bubbles-row">${bubblesHtml}</div>` : ""}
          </div>
        </div>

        <div class="ab-data-hud-bar">
          <div class="ab-hud-main">
            <p class="ab-hud-headline">🔬 Science Data HUD · ${esc(hudHeadline)}</p>
            <div class="ab-hud-eq-row">
              <code class="ab-hud-eq">${esc(hudEq)}</code>
              <span class="ab-hud-metric">📊 ${esc(hudMetric)}</span>
              <span class="ab-hud-pill">🌱 ${esc(volume.organism_short || volume.organism)}</span>
              <span class="ab-hud-pill">🛰️ ${esc(volume.hardware_short || volume.hardware)}</span>
            </div>
            <p class="ab-hud-desc">${esc(hudExplanation)}</p>
          </div>
          <div class="ab-hud-actions">
            <a class="btn-ab-hud-link" href="${esc(volume.osdr_url)}" target="_blank" rel="noopener">🚀 NASA OSDR Study ↗</a>
          </div>
        </div>

        ${
          storyboardNote
            ? `<div class="ab-director-strip">🎬 <strong>Storyboard Choreography:</strong> ${esc(storyboardNote)}</div>`
            : ""
        }
      </article>
    `;
  }

  function renderDebriefTables(tables) {
    if (!tables || !tables.length) return "";
    return tables
      .map(
        (t) => `
        <div class="ab-debrief-table-wrap">
          <table class="ab-debrief-table">
            <thead>
              <tr>
                ${t.headers.map((h) => `<th>${esc(h)}</th>`).join("")}
              </tr>
            </thead>
            <tbody>
              ${t.rows
                .map(
                  (row) => `
                <tr>
                  ${row.map((cell) => `<td>${esc(cell)}</td>`).join("")}
                </tr>
              `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `
      )
      .join("");
  }

  function formatDurationMMSS(sec) {
    const s = Math.max(0, Math.round(Number(sec) || 0));
    const m = Math.floor(s / 60);
    const rem = s % 60;
    return `${m}:${String(rem).padStart(2, "0")}`;
  }

  function renderExperienceSwitcher(volume) {
    if (!volume.video || !volume.video.path) return "";
    const durLabel = formatDurationMMSS(volume.video.duration_sec);
    const isAnime = readerExperience === "anime";
    return `
      <div class="ab-experience-bar" role="tablist" aria-label="Volume viewing format">
        <button type="button" role="tab" class="ab-exp-tab ${isAnime ? "active" : ""}" aria-selected="${isAnime ? "true" : "false"}" data-ab-exp="anime">
          🎬 Watch Anime Short <span class="ab-exp-meta">${esc(durLabel)} · Ghibli Sci-Fi Pilot</span>
        </button>
        <button type="button" role="tab" class="ab-exp-tab ${!isAnime ? "active" : ""}" aria-selected="${!isAnime ? "true" : "false"}" data-ab-exp="storyboard">
          📖 ${volume.pages.length}-Page Storyboard <span class="ab-exp-meta">Panel-by-Panel Reader</span>
        </button>
      </div>
    `;
  }

  function renderAnimeCinemaTheatre(volume) {
    const vid = volume.video;
    if (!vid || !vid.path) return "";
    const chapters = vid.chapters || [];
    const hasYt = Boolean(vid.youtube_id);
    const showingYt = hasYt && useYoutubeEmbed;
    const nextVolObj = (AB_DATA.volumes || []).find((v) => v.volume === volume.volume + 1);
    const nextHasVideo = Boolean(nextVolObj && nextVolObj.video && nextVolObj.video.path);

    const chapBtns = chapters
      .map(
        (ch, idx) => `
        <button type="button" class="ab-cinema-chap-btn ${idx === 0 ? "active" : ""}" data-ab-seek="${Number(ch.start_sec) || 0}" data-ab-chap-act="${ch.act}">
          <span class="ab-chap-time">${formatDurationMMSS(ch.start_sec)}</span>
          <span class="ab-chap-label">${esc(ch.label)}</span>
        </button>
      `
      )
      .join("");

    const ytEmbedUrl = hasYt
      ? `https://www.youtube-nocookie.com/embed/${encodeURIComponent(vid.youtube_id)}?rel=0&modestbranding=1`
      : "";

    return `
      <section class="ab-anime-theatre" id="ab-anime-theatre" aria-label="Studio Ghibli Style Animated Episode Player">
        <div class="ab-cinema-head">
          <div class="ab-cinema-title-wrap">
            <span class="ab-cinema-pill">🎬 EPISODE ${String(volume.volume).padStart(2, "0")} · STUDIO GHIBLI × SCI-FI SERIES</span>
            <h3>${esc(vid.title || volume.title)}</h3>
            <p class="ab-cinema-sub">${esc(vid.style || "Animated Space Botany Short")} · ${formatDurationMMSS(vid.duration_sec)} · ${vid.width || 1920}×${vid.height || 1080} HD</p>
          </div>
          <div class="ab-cinema-head-actions">
            ${
              hasYt
                ? `<button type="button" class="ab-tool-btn ${showingYt ? "active" : ""}" id="btn-ab-toggle-yt">${showingYt ? "🎞 Switch to Direct MP4" : "📺 Switch to YouTube HD"}</button>`
                : ""
            }
            ${
              vid.youtube_url
                ? `<a class="ab-tool-btn ab-yt-watch-btn" href="${esc(vid.youtube_url)}" target="_blank" rel="noopener">▶ Watch on YouTube ↗</a>`
                : ""
            }
            ${
              vid.youtube_playlist_url
                ? `<a class="ab-tool-btn" href="${esc(vid.youtube_playlist_url)}" target="_blank" rel="noopener">📺 YouTube Series Playlist ↗</a>`
                : ""
            }
            ${
              nextHasVideo
                ? `<button type="button" class="ab-tool-btn ${autoPlayNextAnime ? "active" : ""}" id="btn-ab-autoplay-next" title="Automatically advance to Vol. ${volume.volume + 1} when this episode finishes">${autoPlayNextAnime ? "⏭ Auto-Next On" : "⏭ Auto-Next Off"}</button>`
                : ""
            }
            <a class="ab-tool-btn" href="${esc(vid.path)}" download>⬇ Download MP4</a>
          </div>
        </div>

        <div class="ab-cinema-stage">
          ${
            showingYt
              ? `<iframe id="ab-anime-yt-iframe" class="ab-cinema-video" src="${ytEmbedUrl}" title="${esc(vid.title || volume.title)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`
              : `<video id="ab-anime-video" class="ab-cinema-video" controls playsinline preload="metadata"${vid.poster ? ` poster="${esc(vid.poster)}"` : ""}>
                  <source src="${esc(vid.path)}" type="video/mp4">
                  ${vid.subtitles_vtt ? `<track kind="subtitles" srclang="en" label="English + Science Notes" src="${esc(vid.subtitles_vtt)}" default>` : ""}
                  Your browser does not support HTML5 video playback.
                </video>`
          }
        </div>

        ${
          chapBtns
            ? `<div class="ab-cinema-chapters" role="group" aria-label="Jump to Act chapter">${chapBtns}</div>`
            : ""
        }

        <div class="ab-cinema-foot">
          <span>🔬 <strong>Scientific Fidelity:</strong> ${esc(vid.citation || volume.publication)}</span>
          <span class="ab-cinema-tip">Tip: Toggle CC in the player for narration + NASA OSDR data notes, or switch tabs above to compare with the ${volume.pages.length}-page storyboard.${nextHasVideo ? ` Next up: Vol. ${String(nextVolObj.volume).padStart(2, "0")} — ${esc(nextVolObj.title)}.` : ""}</span>
        </div>
      </section>
    `;
  }

  function renderVolumeReader(root, volume) {
    const hasVideo = Boolean(volume.video && volume.video.path);
    const showingAnime = hasVideo && readerExperience === "anime";
    const safePageIdx = Math.max(0, Math.min(volume.pages.length - 1, activePageNum - 1));
    const currentPageObj = volume.pages[safePageIdx] || volume.pages[0] || {};
    const activeActNum = currentPageObj.act_num || 1;
    const actsByNum = {};
    (volume.acts || []).forEach((a) => {
      actsByNum[a.act_num] = a;
    });

    let streamHtml = "";
    if (readerLayout === "scroll") {
      let lastActSeen = 0;
      streamHtml = volume.pages
        .map((p) => {
          const pAct = p.act_num || 1;
          let prefix = "";
          if (pAct !== lastActSeen && actsByNum[pAct]) {
            prefix = renderActFrontispiece(volume, actsByNum[pAct]);
            lastActSeen = pAct;
          }
          return prefix + renderPageArticle(volume, p);
        })
        .join("");
    } else {
      streamHtml = renderPageArticle(volume, currentPageObj);
    }

    const audioOn = window.AstroBotanicaAudio && window.AstroBotanicaAudio.isEnabled();

    const stateClasses = [
      cleanArtMode ? "ab-clean-art" : "",
      !showLettering ? "ab-hide-lettering" : "",
      !showDataHud ? "ab-hide-hud" : ""
    ]
      .filter(Boolean)
      .join(" ");

    const volumeOptionsHtml = (AB_DATA.volumes || [])
      .map((v) => `<option value="${v.volume}" ${v.volume === volume.volume ? "selected" : ""}>Vol ${String(v.volume).padStart(2, "0")}: ${esc(v.accession)} — ${esc(v.title.slice(0, 40))}</option>`)
      .join("");

    root.innerHTML = `
      <div class="ab-reader-shell ${stateClasses}">
        <!-- Sleek Compact Reader Toolbar -->
        <div class="ab-reader-toolbar">
          <div class="ab-toolbar-group ab-toolbar-nav">
            <button class="ab-tool-btn" type="button" id="btn-ab-back">← All 90 Vols</button>
            <button class="ab-tool-btn" type="button" id="btn-ab-prev-vol" title="Previous Volume">◀</button>
            <select id="ab-volume-select" class="ab-vol-dropdown" aria-label="Select Volume">
              ${volumeOptionsHtml}
            </select>
            <button class="ab-tool-btn" type="button" id="btn-ab-next-vol" title="Next Volume">▶</button>
          </div>

          <div class="ab-toolbar-group ab-toolbar-actions">
            <button class="ab-tool-btn ${readerLayout === "cinema" ? "active" : ""}" type="button" data-ab-layout="cinema" title="Single Spread Cinema Mode">🎬 Cinema</button>
            <button class="ab-tool-btn ${readerLayout === "scroll" ? "active" : ""}" type="button" data-ab-layout="scroll" title="Continuous Webtoon Vertical Scroll">📜 Scroll</button>
            <button class="ab-tool-btn ${showLettering && !cleanArtMode ? "active" : ""}" type="button" id="btn-ab-lettering" title="Toggle Manga Dialogue &amp; Captions">💬 Dialogue</button>
            <button class="ab-tool-btn ${showDataHud && !cleanArtMode ? "active" : ""}" type="button" id="btn-ab-hud" title="Toggle OSDR Telemetry HUD">🔬 Telemetry</button>
            <button class="ab-tool-btn ${cleanArtMode ? "active" : ""}" type="button" id="btn-ab-clean" title="View Clean Art Only">🎨 Clean</button>
            <button class="ab-tool-btn ${audioOn ? "active" : ""}" type="button" id="btn-ab-audio" title="Toggle Procedural Space Habitat Ambience &amp; Telemetry SFX">${audioOn ? "🔊 Audio On" : "🔇 Audio"}</button>
            <button class="ab-tool-btn" type="button" id="btn-ab-script" title="Open Full 32-Page Master Script &amp; Cast">📖 Script</button>
            <button class="ab-tool-btn" type="button" id="btn-ab-png" title="Download Active Page as 1400×960 HD PNG">📸 PNG</button>
            <button class="ab-tool-btn" type="button" id="btn-ab-pdf" title="Print Classroom Manga PDF Booklet">🖨️ PDF</button>
            <button class="ab-tool-btn" type="button" id="btn-ab-share" title="Copy Direct Deep Link">🔗 Share</button>
          </div>
        </div>

        <!-- Volume Masthead Card -->
        <header class="ab-reader-header">
          <div class="ab-reader-mini-cover">${renderCoverVisual(volume)}</div>
          <div class="ab-reader-header-meta">
            <div class="ab-meta-chips">
              <span class="ab-chip ab-chip-primary">VOLUME ${String(volume.volume).padStart(2, "0")} OF 90</span>
              <a class="ab-chip ab-chip-link" href="${esc(volume.osdr_url)}" target="_blank" rel="noopener">🛰️ ${esc(volume.accession)} ↗</a>
              ${
                volume.osdr_verified === "live"
                  ? `<span class="ab-chip ab-chip-verified">✅ Live NASA OSDR Verified${volume.sample_count ? ` · n=${volume.sample_count}` : ""}</span>`
                  : `<span class="ab-chip">📚 Archive Verified</span>`
              }
              <span class="ab-chip ab-chip-domain">🧬 ${esc(volume.study_domain || "Spaceflight Botany")}</span>
              <span class="ab-chip">🌌 ${esc(volume.world)}</span>
              <span class="ab-chip">🔬 ${esc(volume.hardware_short || volume.hardware)}</span>
            </div>
            <h2>${esc(volume.title)}</h2>
            <p class="ab-reader-organism"><strong>Target Organism:</strong> ${esc(volume.organism)}</p>
            <p class="ab-reader-pub"><strong>Verified NASA Reference:</strong> ${esc(volume.publication)}</p>
          </div>
        </header>

        <!-- Adaptive K-5 / 6-8 / 9-12 Educational Mission Briefing -->
        ${renderEduBriefingCard(volume)}

        <!-- 3-Act Illustrated Story Architecture Triptych (Cinema Mode) -->
        ${readerLayout === "cinema" || showingAnime ? renderActsTriptych(volume, activeActNum) : ""}

        <!-- Format Switcher (Anime Short vs 32-Page Storyboard, when video exists) -->
        ${renderExperienceSwitcher(volume)}

        <!-- Studio Ghibli Style Animated Episode Cinema Theatre OR Manga Storyboard -->
        ${
          showingAnime
            ? renderAnimeCinemaTheatre(volume)
            : `
          <!-- Filmstrip Page Navigation (Cinema Mode) -->
          ${
            readerLayout === "cinema"
              ? `
            <nav class="ab-filmstrip-nav" aria-label="Manga Page Navigation">
              <button class="ab-tool-btn" type="button" id="btn-ab-prev-page" ${activePageNum <= 1 ? "disabled" : ""}>← Prev</button>
              <div class="ab-filmstrip-thumbs">
                ${volume.pages
                  .map(
                    (p, i) =>
                      `<button class="ab-thumb-btn ${i + 1 === activePageNum ? "active" : ""}" type="button" data-ab-page="${i + 1}" title="${esc(p.page_title || p.act || "")}">P${esc(p.page_label)} · ${esc(shortActLabel(p.act, p.act_num))}</button>`
                  )
                  .join("")}
              </div>
              <button class="ab-tool-btn" type="button" id="btn-ab-next-page" ${activePageNum >= volume.pages.length ? "disabled" : ""}>Next →</button>
            </nav>
          `
              : ""
          }

          <!-- Manga Spreads Stream -->
          <div class="ab-pages-stream">
            ${streamHtml}
          </div>

          ${
            readerLayout === "cinema"
              ? `
            <div class="ab-filmstrip-nav">
              <button class="ab-tool-btn" type="button" id="btn-ab-prev-page-btm" ${activePageNum <= 1 ? "disabled" : ""}>← Previous Page</button>
              <span class="ab-pager-hint">Page ${activePageNum} of ${volume.pages.length} · Use ← / → arrow keys or switch to 📜 Scroll</span>
              <button class="ab-tool-btn" type="button" id="btn-ab-next-page-btm" ${activePageNum >= volume.pages.length ? "disabled" : ""}>Next Page →</button>
            </div>
          `
              : ""
          }
        `
        }

        <!-- Interactive Molecular Cast & Cross-Mission Gene Tracker -->
        ${renderMolecularCastStrip(volume)}

        <!-- Interactive Mission Lab Check Quiz -->
        ${renderMissionLabQuiz(volume)}

        <!-- Official NASA OSDR Ground-Truth Dossier -->
        ${renderVerifiedOsdrDossier(volume)}

        <!-- Mission Debrief & Scientific Findings Section -->
        <section class="ab-debrief-section">
          <div class="ab-debrief-head">
            <h3 style="margin:0 0 6px;">🌟 Mission Debrief &amp; Differential Expression Ledger · Volume ${String(volume.volume).padStart(2, "0")} (${esc(volume.accession)})</h3>
            <p style="margin:0; font-size:0.9rem; color:var(--fg-muted);">
              Authentic NASA Open Science Data Repository transcriptomic, metabolomic, and physiological findings:
            </p>
          </div>

          ${renderDebriefTables(volume.debrief_tables)}

          <div class="ab-takehome-banner">
            <div class="ab-takehome-badge">✨ OPEN SCIENCE REFERENCE</div>
            <p style="margin:10px 0 0; font-size:0.93rem; line-height:1.6;">
              <strong>Verified Citation:</strong> ${esc(volume.publication)}<br>
              <strong>Hardware &amp; Conditions:</strong> ${esc(volume.hardware)}<br>
              <strong>Open Science Dataset:</strong> <a href="${esc(volume.osdr_url)}" target="_blank" rel="noopener">${esc(volume.accession)} on NASA OSDR ↗</a>
            </p>
          </div>
        </section>

        <!-- Native <dialog> 32-Page Master Script & Dramatis Personae Modal -->
        <dialog id="ab-script-dialog" class="ab-script-dialog" aria-labelledby="ab-script-dialog-title">
          <div class="ab-dialog-head">
            <h3 id="ab-script-dialog-title">🎬 32-Page Master Script &amp; Dramatis Personae — Vol. ${String(volume.volume).padStart(2, "0")}: ${esc(volume.title)}</h3>
            <button class="ab-tool-btn" type="button" id="btn-ab-close-dialog">✕ Close</button>
          </div>
          <div class="ab-dialog-body">
            <div class="ab-script-meta-box">
              <p><strong>NASA OSDR Study:</strong> <a href="${esc(volume.osdr_url)}" target="_blank" rel="noopener">${esc(volume.accession)} ↗</a> (${volume.osdr_verified === "live" ? "Live API Verified" : "Archive Record"})</p>
              <p><strong>Organism:</strong> ${esc(volume.organism)}</p>
              <p><strong>Hardware / Setting:</strong> ${esc(volume.hardware)} (${esc(volume.world)})</p>
              <p><strong>Verified Publication:</strong> ${esc(volume.publication)}</p>
            </div>

            ${
              (volume.dramatis_cards && volume.dramatis_cards.length) || volume.dramatis_personae
                ? `
              <div class="ab-dramatis-section">
                <h4>👥 Illustrated Dramatis Personae (Grounded in Study Data)</h4>
                ${
                  volume.dramatis_cards && volume.dramatis_cards.length
                    ? `<div class="ab-dramatis-grid">
                        ${volume.dramatis_cards
                          .map((dc) => {
                            const pSvg =
                              window.AstroBotanicaArtStudio && typeof window.AstroBotanicaArtStudio.renderCastPortraitSVG === "function"
                                ? window.AstroBotanicaArtStudio.renderCastPortraitSVG({ symbol: dc.name, name: dc.name, archetype: dc.archetype, description: dc.description }, volume)
                                : "";
                            return `
                              <div class="ab-dramatis-card">
                                <div class="ab-dramatis-portrait">${pSvg}</div>
                                <div class="ab-dramatis-copy">
                                  <strong>${esc(dc.name)}</strong>
                                  <p>${esc(dc.description)}</p>
                                </div>
                              </div>
                            `;
                          })
                          .join("")}
                      </div>`
                    : ""
                }
                ${volume.dramatis_personae ? `<div class="ab-preformatted-markdown">${formatMarkdown(volume.dramatis_personae)}</div>` : ""}
              </div>
            `
                : ""
            }

            <div class="ab-script-content-section">
              <h4>📜 Complete 32-Page Chapter Script</h4>
              <div class="ab-preformatted-markdown">${formatMarkdown(volume.script_markdown || "Full script in compilation archive.")}</div>
            </div>
          </div>
        </dialog>
      </div>
    `;

    // Sync ambient soundscape domain if audio is active
    if (window.AstroBotanicaAudio && typeof window.AstroBotanicaAudio.setEnvironment === "function") {
      window.AstroBotanicaAudio.setEnvironment(volume.study_domain || "", volume.world || "ISS");
    }

    // Wire Reader Events
    document.getElementById("btn-ab-back")?.addEventListener("click", () => {
      activeVolNum = null;
      activeGeneFocus = null;
      playSfx("click");
      syncHash();
      render();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });

    document.getElementById("btn-ab-prev-vol")?.addEventListener("click", () => {
      playSfx("page");
      stepVolume(-1);
    });
    document.getElementById("btn-ab-next-vol")?.addEventListener("click", () => {
      playSfx("page");
      stepVolume(1);
    });

    document.getElementById("ab-volume-select")?.addEventListener("change", (e) => {
      const vNum = Number(e.target.value);
      if (vNum) {
        playSfx("page");
        openVolume(vNum, 1);
      }
    });

    root.querySelectorAll("[data-ab-layout]").forEach((b) =>
      b.addEventListener("click", () => {
        readerLayout = b.getAttribute("data-ab-layout");
        playSfx("click");
        render();
      })
    );

    document.getElementById("btn-ab-lettering")?.addEventListener("click", () => {
      cleanArtMode = false;
      showLettering = !showLettering;
      playSfx("click");
      render();
    });

    document.getElementById("btn-ab-hud")?.addEventListener("click", () => {
      cleanArtMode = false;
      showDataHud = !showDataHud;
      playSfx("click");
      render();
    });

    document.getElementById("btn-ab-clean")?.addEventListener("click", () => {
      cleanArtMode = !cleanArtMode;
      playSfx("click");
      render();
    });

    document.getElementById("btn-ab-audio")?.addEventListener("click", () => {
      if (window.AstroBotanicaAudio && typeof window.AstroBotanicaAudio.toggle === "function") {
        window.AstroBotanicaAudio.toggle(volume.study_domain || "", volume.world || "ISS");
        render();
      }
    });

    const dlg = document.getElementById("ab-script-dialog");
    document.getElementById("btn-ab-script")?.addEventListener("click", () => {
      playSfx("click");
      openScriptDialog();
    });
    document.getElementById("btn-ab-close-dialog")?.addEventListener("click", () => dlg?.close());
    dlg?.addEventListener("click", (e) => {
      if (e.target === dlg) dlg.close();
    });

    // Experience format switcher (Anime Short vs 32-Page Storyboard)
    root.querySelectorAll("[data-ab-exp]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const nextExp = btn.getAttribute("data-ab-exp");
        if (nextExp && nextExp !== readerExperience) {
          readerExperience = nextExp;
          playSfx("click");
          render();
        }
      })
    );

    // Anime Cinema Theatre chapter seek, YouTube toggle & Auto-Play Next
    document.getElementById("btn-ab-toggle-yt")?.addEventListener("click", () => {
      useYoutubeEmbed = !useYoutubeEmbed;
      playSfx("click");
      render();
    });
    document.getElementById("btn-ab-autoplay-next")?.addEventListener("click", () => {
      autoPlayNextAnime = !autoPlayNextAnime;
      playSfx("click");
      render();
    });

    const animeVideoEl = document.getElementById("ab-anime-video");
    const ytIframeEl = document.getElementById("ab-anime-yt-iframe");
    const chapBtns = Array.from(root.querySelectorAll("[data-ab-seek]"));

    if (ytIframeEl && volume.video && volume.video.youtube_id) {
      chapBtns.forEach((btn, i) =>
        btn.addEventListener("click", () => {
          const sec = Math.floor(Number(btn.getAttribute("data-ab-seek")) || 0);
          ytIframeEl.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(volume.video.youtube_id)}?rel=0&modestbranding=1&start=${sec}&autoplay=1`;
          chapBtns.forEach((b, j) => b.classList.toggle("active", j === i));
          playSfx("click");
        })
      );
    }

    if (animeVideoEl) {
      chapBtns.forEach((btn) =>
        btn.addEventListener("click", () => {
          const sec = Number(btn.getAttribute("data-ab-seek")) || 0;
          animeVideoEl.currentTime = sec;
          if (animeVideoEl.paused) {
            animeVideoEl.play().catch(() => {});
          }
          playSfx("click");
        })
      );
      animeVideoEl.addEventListener("timeupdate", () => {
        const cur = animeVideoEl.currentTime || 0;
        let activeIdx = 0;
        chapBtns.forEach((btn, i) => {
          const start = Number(btn.getAttribute("data-ab-seek")) || 0;
          if (cur >= start - 0.25) activeIdx = i;
        });
        chapBtns.forEach((btn, i) => btn.classList.toggle("active", i === activeIdx));
      });
      animeVideoEl.addEventListener("ended", () => {
        if (!autoPlayNextAnime) return;
        const nextVol = (AB_DATA.volumes || []).find((v) => v.volume === volume.volume + 1);
        if (nextVol && nextVol.video && nextVol.video.path) {
          readerExperience = "anime";
          openVolume(nextVol.volume, 1);
          setTimeout(() => {
            const vEl = document.getElementById("ab-anime-video");
            if (vEl) vEl.play().catch(() => {});
          }, 180);
        }
      });
    }

    // Cross-mission gene focus buttons & 3-Act Triptych jump buttons
    root.querySelectorAll("[data-ab-jump-act-page]").forEach((btn, idx) =>
      btn.addEventListener("click", () => {
        if (showingAnime && animeVideoEl && volume.video && Array.isArray(volume.video.chapters)) {
          const ch = volume.video.chapters[idx];
          if (ch) {
            animeVideoEl.currentTime = Number(ch.start_sec) || 0;
            animeVideoEl.play().catch(() => {});
            document.getElementById("ab-anime-theatre")?.scrollIntoView({ behavior: "smooth", block: "center" });
            playSfx("click");
            return;
          }
        }
        const targetIdx = Number(btn.getAttribute("data-ab-jump-act-page")) || 1;
        activePageNum = Math.max(1, Math.min(volume.pages.length, targetIdx));
        playSfx("page");
        syncHash();
        render();
      })
    );

    root.querySelectorAll("[data-ab-gene-focus]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const sym = btn.getAttribute("data-ab-gene-focus");
        activeGeneFocus = activeGeneFocus === sym ? null : sym;
        playSfx("telemetry");
        render();
      })
    );
    document.getElementById("btn-ab-close-xref")?.addEventListener("click", () => {
      activeGeneFocus = null;
      render();
    });
    root.querySelectorAll("[data-ab-jump-vol]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const vTarget = Number(btn.getAttribute("data-ab-jump-vol"));
        if (vTarget) {
          activeGeneFocus = null;
          playSfx("page");
          openVolume(vTarget, 1);
        }
      })
    );

    // Interactive Mission Lab Quiz buttons
    root.querySelectorAll("[data-ab-quiz-q]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const qi = Number(btn.getAttribute("data-ab-quiz-q"));
        const oi = Number(btn.getAttribute("data-ab-quiz-o"));
        quizAnswers[`${volume.volume}:${qi}`] = oi;
        const qs = volume.quiz || [];
        const isCorrect = qs[qi] && qs[qi].answer_index === oi;
        playSfx(isCorrect ? "success" : "click");
        // Check if all questions for this volume are now answered correctly
        if (qs.length && qs.every((q, idx) => quizAnswers[`${volume.volume}:${idx}`] === q.answer_index)) {
          saveMasteredVol(volume.volume);
        }
        render();
      })
    );

    document.getElementById("btn-ab-png")?.addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const pageObj = volume.pages[Math.max(0, Math.min(volume.pages.length - 1, activePageNum - 1))];
      if (!window.AstroBotanicaExport || !pageObj) return;
      const orig = btn.textContent;
      btn.textContent = "⏳...";
      btn.disabled = true;
      try {
        await window.AstroBotanicaExport.exportPagePNG(volume, pageObj, {
          showLettering: showLettering && !cleanArtMode,
          showDataHud: showDataHud && !cleanArtMode
        });
        btn.textContent = "✅ Saved!";
        playSfx("success");
      } catch (err) {
        console.error("Manga PNG export error:", err);
        btn.textContent = "⚠️ Error";
      } finally {
        btn.disabled = false;
        setTimeout(() => {
          btn.textContent = orig;
        }, 1800);
      }
    });

    document.getElementById("btn-ab-pdf")?.addEventListener("click", () => {
      if (window.AstroBotanicaExport) {
        playSfx("click");
        window.AstroBotanicaExport.printMangaPDF(volume);
      }
    });

    document.getElementById("btn-ab-share")?.addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const orig = btn.textContent;
      syncHash();
      const shareUrl = window.location.href;
      try {
        await navigator.clipboard.writeText(shareUrl);
        btn.textContent = "✅ Copied!";
        playSfx("telemetry");
      } catch (_) {
        btn.textContent = "🔗 Ready!";
      }
      setTimeout(() => {
        btn.textContent = orig;
      }, 1800);
    });

    const goPage = (pNum) => {
      activePageNum = Math.max(1, Math.min(volume.pages.length, pNum));
      playSfx("page");
      syncHash();
      render();
      window.scrollTo({ top: 180, behavior: "smooth" });
    };

    document.getElementById("btn-ab-prev-page")?.addEventListener("click", () => goPage(activePageNum - 1));
    document.getElementById("btn-ab-next-page")?.addEventListener("click", () => goPage(activePageNum + 1));
    document.getElementById("btn-ab-prev-page-btm")?.addEventListener("click", () => goPage(activePageNum - 1));
    document.getElementById("btn-ab-next-page-btm")?.addEventListener("click", () => goPage(activePageNum + 1));

    root.querySelectorAll("[data-ab-page]").forEach((b) =>
      b.addEventListener("click", () => goPage(Number(b.getAttribute("data-ab-page"))))
    );
  }

  function openScriptDialog() {
    const dlg = document.getElementById("ab-script-dialog");
    if (dlg && typeof dlg.showModal === "function") {
      dlg.showModal();
    }
  }

  function formatMarkdown(text) {
    if (!text) return "";
    return esc(text)
      .replace(/### (.*?)\n/g, "<h5>$1</h5>")
      .replace(/## (.*?)\n/g, "<h4>$1</h4>")
      .replace(/# (.*?)\n/g, "<h3>$1</h3>")
      .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*(.*?)\*/g, "<em>$1</em>")
      .replace(/`(.*?)`/g, "<code>$1</code>")
      .replace(/\n\n/g, "<br><br>")
      .replace(/\n- /g, "<br>• ");
  }

  function stepVolume(delta) {
    if (!AB_DATA || !AB_DATA.volumes || !activeVolNum) return;
    const total = AB_DATA.volumes.length;
    let nextNum = activeVolNum + delta;
    if (nextNum < 1) nextNum = total;
    if (nextNum > total) nextNum = 1;
    activeGeneFocus = null;
    openVolume(nextNum, 1);
  }

  function openVolume(volNum, pageNum) {
    if (!AB_DATA || !AB_DATA.volumes) return;
    const found = AB_DATA.volumes.find((v) => v.volume === volNum);
    if (!found) return;
    activeVolNum = found.volume;
    activePageNum = pageNum || 1;
    activeGeneFocus = null;
    if (window.CoSEReader && typeof window.CoSEReader.switchTab === "function") {
      window.CoSEReader.switchTab("astro-botanica");
    }
    syncHash();
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function syncHash() {
    const params = new URLSearchParams();
    params.set("tab", "astro-botanica");
    if (activeVolNum) {
      params.set("vol", String(activeVolNum));
      params.set("page", String(activePageNum));
    }
    history.replaceState(null, "", "#" + params.toString());
  }

  function parseInitialHash() {
    const hash = (window.location.hash || INITIAL_HASH_SNAPSHOT).replace(/^#/, "");
    const fallbackHash = INITIAL_HASH_SNAPSHOT.replace(/^#/, "");
    const params = new URLSearchParams(hash);
    const fallbackParams = new URLSearchParams(fallbackHash);
    if (!AB_DATA) return;
    const vParam = Number(params.get("vol") || params.get("volume") || fallbackParams.get("vol") || fallbackParams.get("volume"));
    const pg = Number(params.get("page") || fallbackParams.get("page") || "1");
    if (vParam && AB_DATA.volumes.some((v) => v.volume === vParam)) {
      activeVolNum = vParam;
      activePageNum = Math.max(1, Math.min(32, pg || 1));
    }
  }

  function render() {
    const root = document.getElementById("astro-botanica-stage");
    if (!root || !AB_DATA) return;
    if (!activeVolNum) {
      renderShowcase(root);
    } else {
      const volume = AB_DATA.volumes.find((v) => v.volume === activeVolNum) || AB_DATA.volumes[0];
      renderVolumeReader(root, volume);
    }
  }

  function init() {
    AB_DATA = window.ASTRO_BOTANICA_DATA;
    if (!AB_DATA) {
      console.warn("ASTRO_BOTANICA_DATA not yet loaded.");
      return;
    }

    parseInitialHash();
    if (activeVolNum) syncHash();
    render();

    window.addEventListener("hashchange", () => {
      const h = window.location.hash.replace(/^#/, "");
      const p = new URLSearchParams(h);
      if (p.get("tab") === "astro-botanica") {
        const vNum = Number(p.get("vol") || p.get("volume"));
        const pg = Number(p.get("page") || "1");
        if (vNum && AB_DATA.volumes.some((v) => v.volume === vNum)) {
          activeVolNum = vNum;
          activePageNum = Math.max(1, Math.min(32, pg || 1));
          render();
        } else if (!vNum && activeVolNum !== null) {
          activeVolNum = null;
          render();
        }
      }
    });

    window.addEventListener("keydown", (e) => {
      const sec = document.getElementById("view-astro-botanica");
      if (!sec || !sec.classList.contains("active") || !activeVolNum || readerLayout !== "cinema") return;
      if (e.target && ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
      const volume = AB_DATA.volumes.find((v) => v.volume === activeVolNum);
      if (!volume) return;
      if (e.key === "ArrowRight" && activePageNum < volume.pages.length) {
        activePageNum += 1;
        playSfx("page");
        syncHash();
        render();
      } else if (e.key === "ArrowLeft" && activePageNum > 1) {
        activePageNum -= 1;
        playSfx("page");
        syncHash();
        render();
      }
    });
  }

  window.AstroBotanicaReader = {
    init,
    render,
    openVolume,
    showShowcase: () => {
      activeVolNum = null;
      activeGeneFocus = null;
      syncHash();
      render();
    }
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
