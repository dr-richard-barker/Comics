/**
 * CoSE Science Comics — Unified Cross-Collection Search Spotlight (Cmd/Ctrl+K)
 * & Persistent "Continue Reading" Hub.
 *
 * Indexes all 504 portal entities across:
 *   - 10 Flagship Graphic Novels (The CoSE Chronicles)
 *   - 90 NASA OSDR AstroBotanical Manga Volumes
 *   - 274 Indexed Molecular Actors / Genes
 *   - 114 Open-Source Research Archive Comics
 *   - 16 Core Concept Constellation Stars
 */
(function () {
  "use strict";

  const HISTORY_KEY = "cose_reading_history_v1";
  const MAX_HISTORY = 6;

  let INDEX = [];
  let activeFilter = "all";
  let currentResults = [];
  let selectedIdx = 0;
  let dialogEl = null;
  let inputEl = null;
  let listEl = null;
  let countEl = null;
  let filterBarEl = null;

  function esc(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed.slice(0, MAX_HISTORY) : [];
    } catch (_) {
      return [];
    }
  }

  function saveHistory(items) {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, MAX_HISTORY)));
    } catch (_) {}
  }

  function recordHistory(entry) {
    if (!entry || !entry.key) return;
    const prev = loadHistory().filter((x) => x.key !== entry.key);
    prev.unshift({ ...entry, ts: Date.now() });
    saveHistory(prev.slice(0, MAX_HISTORY));
    renderContinueBar();
  }

  function clearHistory() {
    try {
      localStorage.removeItem(HISTORY_KEY);
    } catch (_) {}
    renderContinueBar();
    if (dialogEl && dialogEl.open && inputEl && !inputEl.value.trim()) {
      renderResults();
    }
  }

  function buildIndex() {
    const items = [];

    // 1. 10 Flagship Graphic Novels
    const gn = window.COSE_GRAPHIC_NOVELS;
    if (gn && Array.isArray(gn.novels)) {
      for (const n of gn.novels) {
        const ngssText = Array.isArray(n.ngss) ? n.ngss.join(" ") : (n.ngss || "");
        const worldsText = Array.isArray(n.worlds) ? n.worlds.join(" ") : "";
        const castText = Array.isArray(n.cast) ? n.cast.join(" ") : "";
        items.push({
          type: "novel",
          key: `novel:${n.id}`,
          id: n.id,
          badge: `NOVEL ${String(n.volume).padStart(2, "0")}`,
          title: n.title || n.id,
          subtitle: n.subtitle || n.tagline || "",
          meta: `${n.art_style_label || "Graphic Novel"} · ${worldsText || "ISS / Moon / Earth"}`,
          thumb: n.cover && n.cover.has_raster ? n.cover.path : "",
          accent: n.theme_color || "#f59e0b",
          searchExact: [n.id, `vol ${n.volume}`, `novel ${n.volume}`].map((s) => s.toLowerCase()),
          searchBlob: [n.title, n.subtitle, n.tagline, n.art_style_label, worldsText, castText, ngssText, n.take_home]
            .filter(Boolean)
            .join(" ")
            .toLowerCase(),
          open: () => {
            if (window.CoSEGraphicNovels && window.CoSEGraphicNovels.openNovel) {
              window.CoSEGraphicNovels.openNovel(n.id, 1);
            }
          }
        });
      }
    }

    // 2. 90 NASA OSDR AstroBotanical Volumes
    const ab = window.ASTRO_BOTANICA_DATA;
    if (ab && Array.isArray(ab.volumes)) {
      for (const v of ab.volumes) {
        const factorsText = Array.isArray(v.factors) ? v.factors.join(" ") : "";
        const castSyms = (v.molecular_cast || []).map((c) => c.symbol).join(" ");
        const vPad = String(v.volume).padStart(2, "0");
        items.push({
          type: "volume",
          key: `vol:${v.volume}`,
          id: v.volume,
          badge: `VOL ${vPad} · ${v.accession}`,
          title: v.title || v.accession,
          subtitle: v.official_title || v.organism_short || "",
          meta: `${v.world || "ISS"} · ${v.hardware_short || "Spaceflight"} · ${v.study_domain || "Astrobotany"}${v.sample_count ? ` · n=${v.sample_count}` : ""}`,
          thumb: v.cover && v.cover.has_raster ? v.cover.path : "",
          accent: "#10b981",
          searchExact: [
            (v.accession || "").toLowerCase(),
            `vol ${v.volume}`,
            `vol ${vPad}`,
            `volume ${v.volume}`
          ],
          searchBlob: [
            v.accession,
            v.title,
            v.official_title,
            v.organism_short,
            v.hardware_short,
            v.study_domain,
            v.world,
            factorsText,
            castSyms,
            v.publication
          ]
            .filter(Boolean)
            .join(" ")
            .toLowerCase(),
          open: () => {
            if (window.AstroBotanicaReader && window.AstroBotanicaReader.openVolume) {
              window.AstroBotanicaReader.openVolume(v.volume, 1);
            }
          }
        });
      }
    }

    // 3. 274 Indexed Molecular Actors / Genes
    if (ab && ab.gene_index && typeof ab.gene_index === "object") {
      for (const [sym, appearances] of Object.entries(ab.gene_index)) {
        if (!Array.isArray(appearances) || !appearances.length) continue;
        const lead = appearances[0];
        const accList = appearances.slice(0, 4).map((a) => a.accession).join(", ");
        const roles = Array.from(new Set(appearances.map((a) => a.role).filter(Boolean))).slice(0, 2).join(" · ");
        items.push({
          type: "gene",
          key: `gene:${sym}`,
          id: sym,
          badge: `🧬 GENE · ${appearances.length} ${appearances.length === 1 ? "MISSION" : "MISSIONS"}`,
          title: sym,
          subtitle: `${roles || "Molecular Actor"} — Lead: Vol. ${String(lead.volume).padStart(2, "0")} (${lead.accession})`,
          meta: `Featured in ${accList}${appearances.length > 4 ? ` +${appearances.length - 4} more` : ""}`,
          thumb: "",
          accent: "#06b6d4",
          searchExact: [sym.toLowerCase()],
          searchBlob: [sym, roles, ...appearances.map((a) => `${a.accession} ${a.title} ${a.world}`)]
            .filter(Boolean)
            .join(" ")
            .toLowerCase(),
          open: () => {
            if (window.AstroBotanicaReader && window.AstroBotanicaReader.openVolume) {
              window.AstroBotanicaReader.openVolume(lead.volume, 1);
            }
          }
        });
      }
    }

    // 4. 114 Open-Source Research Archive Comics
    const cat = window.COSE_COMICS_DATA;
    if (cat && Array.isArray(cat.comics)) {
      for (const c of cat.comics) {
        const conceptsText = Array.isArray(c.concepts) ? c.concepts.join(" ") : "";
        const castText = Array.isArray(c.cast) ? c.cast.join(" ") : "";
        items.push({
          type: "archive",
          key: `archive:${c.id}`,
          id: c.id,
          badge: `ARCHIVE #${c.issue_number || c.id}`,
          title: c.title || c.id,
          subtitle: c.tagline || c.summary || "",
          meta: `${c.series_title || c.series || "CoSE Research Archive"} · ${c.world || "Open Science"}`,
          thumb: c.cover_webp || "",
          accent: "#8b5cf6",
          searchExact: [(c.id || "").toLowerCase()],
          searchBlob: [
            c.id,
            c.title,
            c.tagline,
            c.summary,
            c.series,
            c.series_title,
            c.world,
            c.equation,
            conceptsText,
            castText
          ]
            .filter(Boolean)
            .join(" ")
            .toLowerCase(),
          open: () => {
            if (window.CoSEReader && window.CoSEReader.openComicInReader) {
              window.CoSEReader.openComicInReader(c.id);
            }
          }
        });
      }
    }

    // 5. 16 Concept Constellation Stars
    if (cat && Array.isArray(cat.concepts)) {
      for (const k of cat.concepts) {
        const kName = k.name || k.label || k.id;
        items.push({
          type: "concept",
          key: `concept:${k.id}`,
          id: k.id,
          badge: "🌌 CONCEPT STAR",
          title: kName,
          subtitle: k.summary || k.tagline || k.description || "Jump to Concept Constellation Star-Atlas",
          meta: "Opens Concept Constellation & illuminates connected works",
          thumb: "",
          accent: k.color || "#f59e0b",
          searchExact: [(k.id || "").toLowerCase(), kName.toLowerCase()],
          searchBlob: [k.id, kName, k.summary, k.tagline, k.description].filter(Boolean).join(" ").toLowerCase(),
          open: () => {
            if (window.CoSEReader && window.CoSEReader.switchTab) {
              window.CoSEReader.switchTab("constellation");
            }
            if (window.CoSEConstellation) {
              setTimeout(() => {
                if (window.CoSEConstellation.resizeCanvas) window.CoSEConstellation.resizeCanvas();
                if (window.CoSEConstellation.selectConceptById) window.CoSEConstellation.selectConceptById(k.id);
              }, 70);
            }
          }
        });
      }
    }

    INDEX = items;
  }

  function scoreItem(item, tokens, rawQuery) {
    let score = 0;
    if (item.searchExact.includes(rawQuery)) score += 120;
    const titleLc = item.title.toLowerCase();
    if (titleLc === rawQuery) score += 100;
    else if (titleLc.startsWith(rawQuery)) score += 65;
    else if (titleLc.includes(rawQuery)) score += 40;

    for (const tok of tokens) {
      if (item.searchExact.some((ex) => ex.includes(tok))) {
        score += 36;
      } else if (titleLc.includes(tok)) {
        score += 24;
      } else if (item.searchBlob.includes(tok)) {
        score += 10;
      } else {
        return 0; // require all tokens to match
      }
    }

    // Gentle editorial tie-breaker favoring flagship novels and OSDR volumes
    if (item.type === "novel") score += 4;
    else if (item.type === "volume") score += 3;
    else if (item.type === "concept") score += 2;
    return score;
  }

  function runQuery(queryStr) {
    const q = (queryStr || "").trim().toLowerCase();
    const pool = activeFilter === "all" ? INDEX : INDEX.filter((it) => it.type === activeFilter);
    if (!q) {
      return [];
    }
    const tokens = q.split(/\s+/).filter(Boolean);
    const scored = [];
    for (const it of pool) {
      const s = scoreItem(it, tokens, q);
      if (s > 0) scored.push({ item: it, score: s });
    }
    scored.sort((a, b) => b.score - a.score);
    return scored.slice(0, 32).map((x) => x.item);
  }

  function openEntry(entry) {
    if (!entry) return;
    closeSpotlight();
    if (typeof entry.open === "function") {
      entry.open();
    } else if (entry.type === "novel" && window.CoSEGraphicNovels) {
      window.CoSEGraphicNovels.openNovel(entry.id, entry.page || 1);
    } else if (entry.type === "volume" && window.AstroBotanicaReader) {
      window.AstroBotanicaReader.openVolume(entry.id, entry.page || 1);
    } else if (entry.type === "archive" && window.CoSEReader) {
      window.CoSEReader.openComicInReader(entry.id);
    }
  }

  function renderResults() {
    if (!listEl || !inputEl) return;
    const raw = inputEl.value.trim();

    if (!raw) {
      const history = loadHistory();
      const quickPicks = [
        { q: "OSD-7", label: "🌱 OSD-7 (Vol. 01)" },
        { q: "HY5", label: "🧬 HY5 Gene" },
        { q: "SOG1", label: "🛡️ SOG1 DNA Repair" },
        { q: "Lunar", label: "🌕 Lunar Regolith" },
        { q: "Veggie", label: "🥬 Veggie Hardware" },
        { q: "Breathless", label: "⚡ Breathless in Zero-G" },
        { q: "Radiation", label: "☢️ Radiation Biology" }
      ];

      currentResults = history.map((h) => ({
        ...h,
        open: () => openEntry(h)
      }));
      selectedIdx = 0;

      if (countEl) {
        countEl.textContent = `${INDEX.length} indexed comics, NASA OSDR missions, genes & concept stars`;
      }

      const histHtml = history.length
        ? `
          <div class="spotlight-section-hdr">
            <span>⏱️ Continue Reading</span>
            <button type="button" class="spotlight-clear-hist" data-clear-history>Clear History</button>
          </div>
          ${history
            .map(
              (h, idx) => `
            <button type="button" class="spotlight-item ${idx === selectedIdx ? "is-selected" : ""}" role="option" id="spotlight-opt-${idx}" aria-selected="${idx === selectedIdx}" data-res-idx="${idx}">
              ${
                h.thumb
                  ? `<img class="spotlight-thumb" src="${esc(h.thumb)}" alt="" loading="lazy">`
                  : `<span class="spotlight-icon-dot" style="background:${esc(h.accent || "#10b981")}">${h.type === "novel" ? "⚡" : h.type === "volume" ? "🌱" : "📚"}</span>`
              }
              <span class="spotlight-item-body">
                <span class="spotlight-item-top">
                  <span class="spotlight-badge" style="border-color:${esc(h.accent || "#10b981")}">${esc(h.badge)}</span>
                  <span class="spotlight-item-title">${esc(h.title)}</span>
                </span>
                <span class="spotlight-item-meta">${esc(h.meta || "")}${h.page ? ` · Resume at Page ${h.page}` : ""}</span>
              </span>
              <span class="spotlight-enter-hint">↵</span>
            </button>`
            )
            .join("")}
        `
        : "";

      listEl.innerHTML = `
        ${histHtml}
        <div class="spotlight-section-hdr"><span>✨ Instant Jump Queries</span></div>
        <div class="spotlight-quick-chips">
          ${quickPicks
            .map(
              (p) => `<button type="button" class="spotlight-quick-chip" data-quick-q="${esc(p.q)}">${esc(p.label)}</button>`
            )
            .join("")}
        </div>
      `;
      bindListEvents();
      return;
    }

    currentResults = runQuery(raw);
    selectedIdx = 0;

    if (countEl) {
      countEl.textContent =
        currentResults.length === 0
          ? `No matches for "${raw}"`
          : `Showing ${currentResults.length} match${currentResults.length === 1 ? "" : "es"} across ${activeFilter === "all" ? "all collections" : activeFilter}`;
    }

    if (!currentResults.length) {
      listEl.innerHTML = `
        <div class="spotlight-empty">
          <p>No matches found for <strong>"${esc(raw)}"</strong>.</p>
          <p>Try searching for a NASA accession (<code>OSD-7</code>, <code>OSD-971</code>), a gene (<code>HY5</code>, <code>SOG1</code>, <code>MET1</code>), hardware (<code>Veggie</code>, <code>EMCS</code>, <code>BRIC</code>), or an organism (<code>Arabidopsis</code>, <code>tomato</code>).</p>
        </div>
      `;
      return;
    }

    listEl.innerHTML = currentResults
      .map(
        (it, idx) => `
      <button type="button" class="spotlight-item ${idx === selectedIdx ? "is-selected" : ""}" role="option" id="spotlight-opt-${idx}" aria-selected="${idx === selectedIdx}" data-res-idx="${idx}">
        ${
          it.thumb
            ? `<img class="spotlight-thumb" src="${esc(it.thumb)}" alt="" loading="lazy">`
            : `<span class="spotlight-icon-dot" style="background:${esc(it.accent || "#10b981")}">${
                it.type === "novel"
                  ? "⚡"
                  : it.type === "volume"
                  ? "🌱"
                  : it.type === "gene"
                  ? "🧬"
                  : it.type === "concept"
                  ? "🌌"
                  : "📚"
              }</span>`
        }
        <span class="spotlight-item-body">
          <span class="spotlight-item-top">
            <span class="spotlight-badge" style="border-color:${esc(it.accent || "#10b981")}">${esc(it.badge)}</span>
            <span class="spotlight-item-title">${esc(it.title)}</span>
          </span>
          ${it.subtitle ? `<span class="spotlight-item-sub">${esc(it.subtitle)}</span>` : ""}
          <span class="spotlight-item-meta">${esc(it.meta)}</span>
        </span>
        <span class="spotlight-enter-hint">↵</span>
      </button>`
      )
      .join("");

    if (inputEl && currentResults.length) {
      inputEl.setAttribute("aria-activedescendant", `spotlight-opt-${selectedIdx}`);
    }
    bindListEvents();
  }

  function bindListEvents() {
    if (!listEl) return;
    listEl.querySelectorAll("[data-res-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = parseInt(btn.getAttribute("data-res-idx"), 10);
        if (!Number.isNaN(idx) && currentResults[idx]) {
          openEntry(currentResults[idx]);
        }
      });
      btn.addEventListener("mouseenter", () => {
        const idx = parseInt(btn.getAttribute("data-res-idx"), 10);
        if (!Number.isNaN(idx)) updateSelection(idx);
      });
    });
    listEl.querySelectorAll("[data-quick-q]").forEach((chip) => {
      chip.addEventListener("click", () => {
        if (!inputEl) return;
        inputEl.value = chip.getAttribute("data-quick-q") || "";
        activeFilter = "all";
        syncFilterButtons();
        renderResults();
        inputEl.focus();
      });
    });
    const clearBtn = listEl.querySelector("[data-clear-history]");
    if (clearBtn) {
      clearBtn.addEventListener("click", clearHistory);
    }
  }

  function updateSelection(nextIdx) {
    if (!currentResults.length || !listEl) return;
    selectedIdx = (nextIdx + currentResults.length) % currentResults.length;
    listEl.querySelectorAll("[data-res-idx]").forEach((el, idx) => {
      const isSel = idx === selectedIdx;
      el.classList.toggle("is-selected", isSel);
      el.setAttribute("aria-selected", isSel ? "true" : "false");
      if (isSel) {
        el.scrollIntoView({ block: "nearest" });
      }
    });
    if (inputEl) {
      inputEl.setAttribute("aria-activedescendant", `spotlight-opt-${selectedIdx}`);
    }
  }

  function syncFilterButtons() {
    if (!filterBarEl) return;
    filterBarEl.querySelectorAll("[data-sp-filter]").forEach((b) => {
      const isAct = b.getAttribute("data-sp-filter") === activeFilter;
      b.classList.toggle("active", isAct);
      b.setAttribute("aria-pressed", isAct ? "true" : "false");
    });
  }

  function openSpotlight(initialQuery) {
    if (!dialogEl) return;
    if (!INDEX.length) buildIndex();
    if (!dialogEl.open) {
      if (typeof dialogEl.showModal === "function") {
        dialogEl.showModal();
      } else {
        dialogEl.setAttribute("open", "");
      }
    }
    if (typeof initialQuery === "string" && inputEl) {
      inputEl.value = initialQuery;
    }
    renderResults();
    requestAnimationFrame(() => {
      if (inputEl) {
        inputEl.focus();
        inputEl.select();
      }
    });
  }

  function closeSpotlight() {
    if (dialogEl && dialogEl.open) {
      dialogEl.close();
    }
  }

  function renderContinueBar() {
    const bar = document.getElementById("continue-reading-bar");
    if (!bar) return;
    const hist = loadHistory();
    if (!hist.length) {
      bar.hidden = true;
      bar.innerHTML = "";
      return;
    }
    bar.hidden = false;
    bar.innerHTML = `
      <div class="wrap continue-bar-inner">
        <span class="continue-bar-label">⏱️ Continue Reading:</span>
        <div class="continue-bar-pills">
          ${hist
            .slice(0, 4)
            .map(
              (h, idx) => `
            <button type="button" class="continue-pill" data-continue-idx="${idx}" title="Resume ${esc(h.title)}">
              ${h.thumb ? `<img class="continue-pill-thumb" src="${esc(h.thumb)}" alt="" loading="lazy">` : ""}
              <span class="continue-pill-badge">${esc(h.badge)}</span>
              <span class="continue-pill-title">${esc(h.title)}</span>
              ${h.page ? `<span class="continue-pill-pg">P.${h.page}</span>` : ""}
            </button>`
            )
            .join("")}
        </div>
        <button type="button" class="continue-clear-btn" data-continue-clear aria-label="Clear reading history" title="Clear recent history">✕</button>
      </div>
    `;
    bar.querySelectorAll("[data-continue-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = parseInt(btn.getAttribute("data-continue-idx"), 10);
        const cur = loadHistory();
        if (cur[idx]) openEntry(cur[idx]);
      });
    });
    const clr = bar.querySelector("[data-continue-clear]");
    if (clr) clr.addEventListener("click", clearHistory);
  }

  function installHistoryHooks() {
    // Wrap CoSEGraphicNovels.openNovel
    if (window.CoSEGraphicNovels && typeof window.CoSEGraphicNovels.openNovel === "function" && !window.CoSEGraphicNovels.__spotlightWrapped) {
      const origNovel = window.CoSEGraphicNovels.openNovel;
      window.CoSEGraphicNovels.openNovel = function (novelId, pageNum) {
        const gn = window.COSE_GRAPHIC_NOVELS;
        const n = gn && gn.novels ? gn.novels.find((x) => x.id === novelId) : null;
        if (n) {
          recordHistory({
            type: "novel",
            key: `novel:${n.id}`,
            id: n.id,
            page: pageNum || 1,
            badge: `NOVEL ${String(n.volume).padStart(2, "0")}`,
            title: n.title,
            meta: n.art_style_label || "The CoSE Chronicles",
            thumb: n.cover && n.cover.has_raster ? n.cover.path : "",
            accent: n.theme_color || "#f59e0b"
          });
        }
        return origNovel.apply(this, arguments);
      };
      window.CoSEGraphicNovels.__spotlightWrapped = true;
    }

    // Wrap AstroBotanicaReader.openVolume
    if (window.AstroBotanicaReader && typeof window.AstroBotanicaReader.openVolume === "function" && !window.AstroBotanicaReader.__spotlightWrapped) {
      const origVol = window.AstroBotanicaReader.openVolume;
      window.AstroBotanicaReader.openVolume = function (volNum, pageNum) {
        const ab = window.ASTRO_BOTANICA_DATA;
        const v = ab && ab.volumes ? ab.volumes.find((x) => x.volume === volNum) : null;
        if (v) {
          recordHistory({
            type: "volume",
            key: `vol:${v.volume}`,
            id: v.volume,
            page: pageNum || 1,
            badge: `VOL ${String(v.volume).padStart(2, "0")} · ${v.accession}`,
            title: v.title,
            meta: `${v.world || "ISS"} · ${v.hardware_short || "NASA OSDR"}`,
            thumb: v.cover && v.cover.has_raster ? v.cover.path : "",
            accent: "#10b981"
          });
        }
        return origVol.apply(this, arguments);
      };
      window.AstroBotanicaReader.__spotlightWrapped = true;
    }

    // Wrap CoSEReader.openComicInReader
    if (window.CoSEReader && typeof window.CoSEReader.openComicInReader === "function" && !window.CoSEReader.__spotlightWrapped) {
      const origComic = window.CoSEReader.openComicInReader;
      window.CoSEReader.openComicInReader = function (comicId) {
        const cat = window.COSE_COMICS_DATA;
        const c = cat && cat.comics ? cat.comics.find((x) => x.id === comicId) : null;
        if (c) {
          recordHistory({
            type: "archive",
            key: `archive:${c.id}`,
            id: c.id,
            badge: `ARCHIVE #${c.issue_number || c.id}`,
            title: c.title,
            meta: c.series_title || c.series || "CoSE Archive",
            thumb: c.cover_webp || "",
            accent: "#8b5cf6"
          });
        }
        return origComic.apply(this, arguments);
      };
      window.CoSEReader.__spotlightWrapped = true;
    }

    // Also track deep links / hash changes (e.g., #ab=1&p=4 or #novel=vol-01&p=3)
    window.addEventListener("hashchange", syncFromHash);
    setTimeout(syncFromHash, 120);
  }

  function syncFromHash() {
    const hash = window.location.hash.replace(/^#/, "");
    if (!hash) return;
    const params = new URLSearchParams(hash);
    if (params.has("ab")) {
      const vnum = parseInt(params.get("ab"), 10);
      const pg = parseInt(params.get("p") || "1", 10);
      const ab = window.ASTRO_BOTANICA_DATA;
      const v = ab && ab.volumes ? ab.volumes.find((x) => x.volume === vnum) : null;
      if (v) {
        recordHistory({
          type: "volume",
          key: `vol:${v.volume}`,
          id: v.volume,
          page: Number.isNaN(pg) ? 1 : pg,
          badge: `VOL ${String(v.volume).padStart(2, "0")} · ${v.accession}`,
          title: v.title,
          meta: `${v.world || "ISS"} · ${v.hardware_short || "NASA OSDR"}`,
          thumb: v.cover && v.cover.has_raster ? v.cover.path : "",
          accent: "#10b981"
        });
      }
    } else if (params.has("novel")) {
      const nid = params.get("novel");
      const pg = parseInt(params.get("p") || "1", 10);
      const gn = window.COSE_GRAPHIC_NOVELS;
      const n = gn && gn.novels ? gn.novels.find((x) => x.id === nid) : null;
      if (n) {
        recordHistory({
          type: "novel",
          key: `novel:${n.id}`,
          id: n.id,
          page: Number.isNaN(pg) ? 1 : pg,
          badge: `NOVEL ${String(n.volume).padStart(2, "0")}`,
          title: n.title,
          meta: n.art_style_label || "The CoSE Chronicles",
          thumb: n.cover && n.cover.has_raster ? n.cover.path : "",
          accent: n.theme_color || "#f59e0b"
        });
      }
    }
  }

  function init() {
    dialogEl = document.getElementById("spotlight-dialog");
    inputEl = document.getElementById("spotlight-input");
    listEl = document.getElementById("spotlight-results");
    countEl = document.getElementById("spotlight-count");
    filterBarEl = document.getElementById("spotlight-filters");

    const triggerBtn = document.getElementById("spotlight-trigger-btn");
    const closeBtn = document.getElementById("spotlight-close-btn");
    const kbdHint = document.getElementById("spotlight-kbd-hint");

    // Adapt shortcut hint for Windows/Linux vs macOS
    if (kbdHint && navigator.platform && !/Mac|iPhone|iPad/i.test(navigator.platform)) {
      kbdHint.textContent = "Ctrl K";
    }

    buildIndex();
    installHistoryHooks();
    renderContinueBar();

    if (triggerBtn) {
      triggerBtn.addEventListener("click", () => openSpotlight());
    }
    if (closeBtn) {
      closeBtn.addEventListener("click", closeSpotlight);
    }

    // Light-dismiss backdrop click fallback for browsers without native closedby="any"
    if (dialogEl) {
      dialogEl.addEventListener("click", (e) => {
        if (e.target === dialogEl) closeSpotlight();
      });
    }

    if (inputEl) {
      inputEl.addEventListener("input", () => {
        renderResults();
      });
      inputEl.addEventListener("keydown", (e) => {
        if (e.key === "ArrowDown") {
          e.preventDefault();
          updateSelection(selectedIdx + 1);
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          updateSelection(selectedIdx - 1);
        } else if (e.key === "Enter") {
          if (currentResults[selectedIdx]) {
            e.preventDefault();
            openEntry(currentResults[selectedIdx]);
          }
        }
      });
    }

    if (filterBarEl) {
      filterBarEl.querySelectorAll("[data-sp-filter]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeFilter = btn.getAttribute("data-sp-filter") || "all";
          syncFilterButtons();
          renderResults();
          if (inputEl) inputEl.focus();
        });
      });
    }

    // Global keyboard shortcut: Cmd+K / Ctrl+K, or "/" outside editable fields
    window.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (dialogEl && dialogEl.open) {
          closeSpotlight();
        } else {
          openSpotlight();
        }
        return;
      }
      if (
        e.key === "/" &&
        !e.metaKey &&
        !e.ctrlKey &&
        !e.altKey &&
        (!dialogEl || !dialogEl.open) &&
        !/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement && document.activeElement.tagName) || "") &&
        !(document.activeElement && document.activeElement.isContentEditable)
      ) {
        e.preventDefault();
        openSpotlight();
      }
    });
  }

  window.CoSESpotlight = {
    open: openSpotlight,
    close: closeSpotlight,
    recordHistory,
    clearHistory
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
