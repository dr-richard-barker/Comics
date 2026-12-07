/**
 * CoSE Science Comics — Unified Celestial Concept Constellation Explorer (v3)
 * Renders an interactive, animated 4-ring Celestial Star-Atlas & Cosmic Orrery uniting:
 *  - Core Ring (Innermost): 10 Flagship Graphic Novels (The CoSE Chronicles — with live AI cover medallions)
 *  - Concept Ring: 16 Core Scientific Concept Stars (custom vector scientific crests + glowing coronas)
 *  - Middle Ring: 90 Verified AstroBotanical GeneLab Graphical Catalogue Manga Volumes (faceted emerald gems)
 *  - Outer Ring: 114 Open-Source Research Archive Comic Issues (8 thematic nebula arcs)
 *
 * Artistic features:
 *  - Dual-theme celestial backdrops: Deep-Space Cosmic Nebula (Dark) & Vintage Engraved Star-Chart (Light)
 *  - Ornate astrolabe degree ring, compass rose, twinkling multi-spectral starfield, and CoSE Living Core
 *  - Curved quadratic Bezier constellation filaments with animated traveling data-photon pulses
 *  - Floating live cover-art HUD tooltip, layer toggles, PNG Star-Map export & richly illustrated Inspector
 */
(function () {
  "use strict";

  let canvas = null;
  let ctx = null;
  let nodes = [];
  let links = [];
  let stars = [];
  let selectedNode = null;
  let hoveredNode = null;
  let draggingNode = null;
  let animFrame = null;
  let width = 960;
  let height = 680;
  let onOpenComicCallback = null;
  let animTime = 0;
  let pulseEnabled = true;
  let pointerPos = { x: 0, y: 0, inside: false };

  // Layer visibility toggles
  const visibleLayers = {
    novel: true,
    concept: true,
    astro: true,
    comic: true
  };

  // Preloaded WebP thumbnail cache for crisp canvas medallions
  const thumbCache = new Map();

  function getThumbnail(path) {
    if (!path) return null;
    const cached = thumbCache.get(path);
    if (cached) return cached.loaded ? cached.img : null;
    const img = new Image();
    img.decoding = "async";
    const entry = { img, loaded: false };
    thumbCache.set(path, entry);
    img.onload = () => {
      entry.loaded = true;
      if (!pulseEnabled) drawConstellation();
    };
    img.src = path;
    return null;
  }

  // Deterministic PRNG for twinkling starfield
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function buildStarfield() {
    const rand = mulberry32(20261207);
    const spectral = ["#ffffff", "#bae6fd", "#fde68a", "#c4b5fd", "#a7f3d0", "#fecdd3"];
    stars = [];
    for (let i = 0; i < 230; i++) {
      stars.push({
        nx: rand(),
        ny: rand(),
        r: rand() < 0.1 ? 1.8 + rand() * 1.1 : 0.45 + rand() * 1.1,
        baseAlpha: 0.22 + rand() * 0.65,
        phase: rand() * Math.PI * 2,
        speed: 0.6 + rand() * 1.8,
        color: spectral[Math.floor(rand() * spectral.length)],
        sparkle: rand() < 0.08
      });
    }
  }

  function mapAstroVolumeConcepts(vol) {
    const concepts = new Set(["spaceflight-omics"]);
    const domain = (vol.study_domain || "").toLowerCase();
    const blob = `${vol.title} ${vol.official_title || ""} ${vol.hardware} ${vol.world}`.toLowerCase();

    if (domain.includes("radiation") || blob.includes("gamma") || blob.includes("sog1")) {
      concepts.add("cosmic-radiation-dna");
    }
    if (domain.includes("epigenet") || domain.includes("methyl") || blob.includes("bisulfite") || blob.includes("splicing")) {
      concepts.add("epigenetics-chromatin");
    }
    if (vol.world === "Moon" || vol.world === "Mars" || domain.includes("regolith") || blob.includes("apollo")) {
      concepts.add("regolith-isru");
    }
    if (domain.includes("crop") || domain.includes("nutrition") || vol.world === "Polar Analog" || blob.includes("veggie") || blob.includes("eden iss")) {
      concepts.add("closed-loop-blss");
      concepts.add("astronaut-health");
    }
    if (domain.includes("gravitrop") || domain.includes("cell wall") || blob.includes("statolith") || blob.includes("auxin") || blob.includes("skew")) {
      concepts.add("gravitropism-statoliths");
      concepts.add("microgravity-buoyancy");
    }
    if (domain.includes("atmosphere") || domain.includes("hypobar") || blob.includes("anoxia") || blob.includes("hypoxia")) {
      concepts.add("boundary-layer-cfd");
      concepts.add("microgravity-buoyancy");
    }
    if (domain.includes("light") || domain.includes("photo")) {
      concepts.add("photorespiration-carbon");
      concepts.add("circadian-calcium-ros");
    }
    if (domain.includes("hormone") || domain.includes("metabolic") || blob.includes("ros") || blob.includes("calcium") || blob.includes("ethylene")) {
      concepts.add("circadian-calcium-ros");
    }
    if (blob.includes("magnetic") || blob.includes("magnet")) {
      concepts.add("magnetobiology-quantum");
    }
    if (blob.includes("single-cell") || blob.includes("single cell")) {
      concepts.add("single-cell-atlases");
    }
    if (blob.includes("fungi") || blob.includes("fungal") || blob.includes("microbiome")) {
      concepts.add("mycoponics-fungi");
    }
    return Array.from(concepts);
  }

  function mapNovelConcepts(novel, comicsById) {
    const counts = new Map();
    (novel.source_comic_ids || []).forEach((cid) => {
      const cm = comicsById[cid];
      if (!cm || !cm.concepts) return;
      cm.concepts.forEach((con) => {
        counts.set(con, (counts.get(con) || 0) + 1);
      });
    });
    return Array.from(counts.entries())
      .sort((a, b) => b[1] - a[1])
      .slice(0, 4)
      .map(([cid]) => cid);
  }

  function initConstellation(data, openComicCb) {
    onOpenComicCallback = openComicCb;
    canvas = document.getElementById("constellation-canvas");
    if (!canvas || !data) return;
    ctx = canvas.getContext("2d");

    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      pulseEnabled = false;
    }

    buildStarfield();
    buildGraphModel(data);
    mountCanvasControls();
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    canvas.addEventListener("mousemove", onPointerMove);
    canvas.addEventListener("mouseleave", onPointerLeave);
    canvas.addEventListener("mousedown", onPointerDown);
    window.addEventListener("mouseup", onPointerUp);

    renderConceptShelf(data);
    updateInspector(null);
    startSimulation();
  }

  function mountCanvasControls() {
    const stage = canvas && canvas.parentElement;
    if (!stage || stage.querySelector(".constellation-hud-controls")) return;

    const bar = document.createElement("div");
    bar.className = "constellation-hud-controls";
    bar.innerHTML = `
      <div class="chud-group" role="group" aria-label="Toggle Constellation Rings">
        <button class="chud-btn active" type="button" data-ring-toggle="novel" title="Toggle 10 Flagship Graphic Novels">⚡ Novels (10)</button>
        <button class="chud-btn active" type="button" data-ring-toggle="concept" title="Toggle 16 Core Concepts">✦ Concepts (16)</button>
        <button class="chud-btn active" type="button" data-ring-toggle="astro" title="Toggle 90 AstroBotanical Manga Volumes">◆ Manga (90)</button>
        <button class="chud-btn active" type="button" data-ring-toggle="comic" title="Toggle 114 Research Archive Issues">● Archive (114)</button>
      </div>
      <div class="chud-group">
        <button class="chud-btn ${pulseEnabled ? "active" : ""}" type="button" id="btn-const-pulse" title="Toggle cosmic shimmer and orbital data-photon pulses">✨ Animate</button>
        <button class="chud-btn" type="button" id="btn-const-reset" title="Reset star positions and clear selection">🎯 Reset</button>
        <button class="chud-btn chud-export" type="button" id="btn-const-png" title="Export high-resolution Celestial Star-Atlas PNG poster">📸 Save Poster</button>
      </div>
    `;
    stage.insertBefore(bar, canvas);

    bar.querySelectorAll("[data-ring-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-ring-toggle");
        visibleLayers[key] = !visibleLayers[key];
        btn.classList.toggle("active", visibleLayers[key]);
        if (selectedNode && !visibleLayers[selectedNode.type]) {
          selectedNode = null;
          updateInspector(null);
        }
        drawConstellation();
      });
    });

    bar.querySelector("#btn-const-pulse")?.addEventListener("click", (e) => {
      pulseEnabled = !pulseEnabled;
      e.currentTarget.classList.toggle("active", pulseEnabled);
      startSimulation();
    });

    bar.querySelector("#btn-const-reset")?.addEventListener("click", () => {
      selectedNode = null;
      hoveredNode = null;
      Object.keys(visibleLayers).forEach((k) => (visibleLayers[k] = true));
      bar.querySelectorAll("[data-ring-toggle]").forEach((b) => b.classList.add("active"));
      layoutNodes();
      updateInspector(null);
      highlightActiveConceptPill(null);
      drawConstellation();
    });

    bar.querySelector("#btn-const-png")?.addEventListener("click", () => {
      if (!canvas) return;
      drawConstellation();
      const a = document.createElement("a");
      a.download = "CoSE_Space_Biology_Concept_Constellation.png";
      a.href = canvas.toDataURL("image/png");
      document.body.appendChild(a);
      a.click();
      a.remove();
    });
  }

  function resizeCanvas() {
    if (!canvas) return;
    const rect = canvas.parentElement.getBoundingClientRect();
    width = Math.max(640, Math.floor((rect.width || 960) - 24));
    height = Math.max(620, Math.min(720, Math.floor(width * 0.72)));
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = width + "px";
    canvas.style.height = height + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    layoutNodes();
    drawConstellation();
  }

  function buildGraphModel(data) {
    nodes = [];
    links = [];

    const validConceptIds = new Set((data.concepts || []).map((c) => c.id));
    const comicsById = {};
    (data.comics || []).forEach((c) => (comicsById[c.id] = c));

    // Ring 0 (Inner Core): 10 Flagship Graphic Novels (The CoSE Chronicles)
    const novels = (window.COSE_GRAPHIC_NOVELS && window.COSE_GRAPHIC_NOVELS.novels) || [];
    novels.forEach((nov, idx) => {
      const nodeId = "novel:" + nov.id;
      const mapped = mapNovelConcepts(nov, comicsById).filter((cid) => validConceptIds.has(cid));
      const coverPath = nov.cover && nov.cover.has_raster ? nov.cover.path : null;
      if (coverPath) getThumbnail(coverPath);
      nodes.push({
        id: nodeId,
        rawId: nov.id,
        type: "novel",
        volume: nov.volume,
        label: `Vol. ${String(nov.volume).padStart(2, "0")}: ${nov.title}`,
        subtitle: nov.subtitle,
        tagline: nov.tagline,
        take_home: nov.take_home,
        art_style_family: nov.art_style_family,
        art_style_label: nov.art_style_label,
        worlds: nov.worlds || [],
        perspectives: nov.perspectives || [],
        coverPath,
        color: nov.theme_color || "#f59e0b",
        accent: nov.accent_color || "#fde047",
        concepts: mapped,
        radius: 15.5,
        ringIndex: idx,
        totalRing: novels.length,
        x: 0,
        y: 0
      });

      mapped.forEach((cid) => {
        links.push({
          source: "concept:" + cid,
          target: nodeId,
          conceptId: cid,
          linkType: "novel"
        });
      });
    });

    // Ring 1 (Concept Ring): 16 Core Scientific Concept Stars
    data.concepts.forEach((c, idx) => {
      nodes.push({
        id: "concept:" + c.id,
        rawId: c.id,
        type: "concept",
        label: c.name,
        shortLabel: c.tag,
        emoji: c.emoji,
        color: c.color,
        ngss: c.ngss,
        k5: c.k5,
        ms: c.ms,
        hs: c.hs,
        radius: 21,
        ringIndex: idx,
        totalRing: data.concepts.length,
        x: 0,
        y: 0
      });
    });

    // Ring 2 (Middle): 90 Verified AstroBotanical NASA OSDR Manga Volumes
    const abVolumes = (window.ASTRO_BOTANICA_DATA && window.ASTRO_BOTANICA_DATA.volumes) || [];
    abVolumes.forEach((vol, idx) => {
      const nodeId = "ab:" + vol.volume;
      const mappedConcepts = mapAstroVolumeConcepts(vol).filter((cid) => validConceptIds.has(cid));
      const coverPath = vol.cover_webp || (vol.cover && vol.cover.has_raster ? vol.cover.path : null);
      nodes.push({
        id: nodeId,
        rawId: vol.volume,
        type: "astro",
        volume: vol.volume,
        accession: vol.accession,
        label: `Vol ${String(vol.volume).padStart(2, "0")}: ${vol.title}`,
        official_title: vol.official_title || vol.title,
        world: vol.world,
        hardware: vol.hardware_short || vol.hardware,
        sample_count: vol.sample_count || 0,
        osdr_verified: vol.osdr_verified,
        osdr_url: vol.osdr_url,
        study_domain: vol.study_domain,
        coverPath,
        hasAiCover: Boolean(coverPath),
        concepts: mappedConcepts,
        color: vol.osdr_verified === "live" ? "#10b981" : "#38bdf8",
        radius: coverPath ? 6.6 : 5.4,
        ringIndex: idx,
        totalRing: abVolumes.length,
        x: 0,
        y: 0
      });

      mappedConcepts.forEach((cid) => {
        links.push({
          source: "concept:" + cid,
          target: nodeId,
          conceptId: cid,
          linkType: "astro"
        });
      });
    });

    // Ring 3 (Outer): 114 Open-Source Research Archive Issues
    data.comics.forEach((comic, idx) => {
      const nodeId = "comic:" + comic.id;
      nodes.push({
        id: nodeId,
        rawId: comic.id,
        type: "comic",
        issue_number: comic.issue_number,
        label: `#${comic.issue_number} ${comic.title}`,
        comic_title: comic.comic_title,
        emoji: comic.emoji,
        color: comic.series_color,
        series_title: comic.series_title,
        take_home: comic.take_home,
        concepts: comic.concepts,
        radius: 6.2,
        ringIndex: idx,
        totalRing: data.comics.length,
        x: 0,
        y: 0
      });

      comic.concepts.forEach((cid) => {
        links.push({
          source: "concept:" + cid,
          target: nodeId,
          conceptId: cid,
          linkType: "comic"
        });
      });
    });
  }

  function layoutNodes() {
    const cx = width * 0.5;
    const cy = height * 0.51;
    const minDim = Math.min(width, height);
    const novelR = minDim * 0.135;
    const conceptR = minDim * 0.265;
    const midR = minDim * 0.375;
    const outerR = minDim * 0.462;

    nodes.forEach((n) => {
      const angle = (n.ringIndex / Math.max(1, n.totalRing)) * Math.PI * 2 - Math.PI / 2;
      n.angle = angle;
      if (n.type === "novel") {
        n.x = cx + Math.cos(angle) * novelR;
        n.y = cy + Math.sin(angle) * novelR;
      } else if (n.type === "concept") {
        n.x = cx + Math.cos(angle) * conceptR;
        n.y = cy + Math.sin(angle) * conceptR;
      } else if (n.type === "astro") {
        const r = midR + (n.ringIndex % 2 === 0 ? -9 : 9);
        n.x = cx + Math.cos(angle) * r;
        n.y = cy + Math.sin(angle) * r;
      } else {
        const r = outerR + (n.ringIndex % 2 === 0 ? -10 : 10);
        n.x = cx + Math.cos(angle) * r;
        n.y = cy + Math.sin(angle) * r;
      }
    });
  }

  function startSimulation() {
    if (animFrame) {
      cancelAnimationFrame(animFrame);
      animFrame = null;
    }
    if (!pulseEnabled) {
      drawConstellation();
      return;
    }
    let lastTs = 0;
    function tick(ts) {
      if (!canvas) return;
      const view = document.getElementById("view-constellation");
      const isVisible = !view || view.classList.contains("active");
      if (isVisible) {
        const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0.016;
        animTime += dt;
        drawConstellation();
      }
      lastTs = ts;
      animFrame = requestAnimationFrame(tick);
    }
    animFrame = requestAnimationFrame(tick);
  }

  function getConnectedSet(node) {
    const set = new Set();
    if (!node) return set;
    set.add(node.id);
    links.forEach((l) => {
      if (l.source === node.id) set.add(l.target);
      if (l.target === node.id) set.add(l.source);
    });
    return set;
  }

  function hexToRgba(hex, alpha) {
    if (!hex || !hex.startsWith("#")) return `rgba(56, 189, 248, ${alpha})`;
    const clean = hex.slice(1);
    const full = clean.length === 3 ? clean.split("").map((c) => c + c).join("") : clean;
    const r = parseInt(full.slice(0, 2), 16);
    const g = parseInt(full.slice(2, 4), 16);
    const b = parseInt(full.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  // Bespoke Crisp Vector Scientific Emblems for all 16 Core Concepts
  function drawConceptEmblem(c, conceptId, x, y, r, strokeColor, isLight) {
    c.save();
    c.translate(x, y);
    c.strokeStyle = strokeColor;
    c.fillStyle = strokeColor;
    c.lineWidth = 1.7;
    c.lineCap = "round";
    c.lineJoin = "round";
    const s = r * 0.56;

    switch (conceptId) {
      case "microgravity-buoyancy": {
        // Zero-G floating droplet + double orbital rings
        c.beginPath();
        c.ellipse(0, 0, s * 1.05, s * 0.42, -0.5, 0, Math.PI * 2);
        c.stroke();
        c.beginPath();
        c.ellipse(0, 0, s * 1.05, s * 0.42, 0.5, 0, Math.PI * 2);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.34, 0, Math.PI * 2);
        c.fill();
        break;
      }
      case "boundary-layer-cfd": {
        // Leaf silhouette + wavy laminar airflow streamlines
        c.beginPath();
        c.moveTo(-s * 0.9, -s * 0.55);
        c.quadraticCurveTo(0, -s * 0.95, s * 0.9, -s * 0.55);
        c.moveTo(-s * 0.95, 0);
        c.quadraticCurveTo(0, -s * 0.35, s * 0.95, 0);
        c.moveTo(-s * 0.9, s * 0.55);
        c.quadraticCurveTo(0, s * 0.2, s * 0.9, s * 0.55);
        c.stroke();
        break;
      }
      case "photorespiration-carbon": {
        // Sun-leaf + O2/CO2 exchange loop
        c.beginPath();
        c.moveTo(-s * 0.75, s * 0.7);
        c.quadraticCurveTo(-s * 0.8, -s * 0.5, s * 0.75, -s * 0.75);
        c.quadraticCurveTo(s * 0.5, s * 0.75, -s * 0.75, s * 0.7);
        c.stroke();
        c.beginPath();
        c.moveTo(-s * 0.65, s * 0.6);
        c.lineTo(s * 0.4, -s * 0.4);
        c.stroke();
        break;
      }
      case "gravitropism-statoliths": {
        // Faceted compass diamond + downward gravity arrow
        c.beginPath();
        c.moveTo(0, -s * 0.95);
        c.lineTo(s * 0.65, 0);
        c.lineTo(0, s * 0.95);
        c.lineTo(-s * 0.65, 0);
        c.closePath();
        c.stroke();
        c.beginPath();
        c.moveTo(0, -s * 0.35);
        c.lineTo(0, s * 0.45);
        c.moveTo(-s * 0.28, s * 0.18);
        c.lineTo(0, s * 0.48);
        c.lineTo(s * 0.28, s * 0.18);
        c.stroke();
        break;
      }
      case "cosmic-radiation-dna": {
        // Hexagonal protective shield + radiation star
        c.beginPath();
        for (let i = 0; i < 6; i++) {
          const a = (i * Math.PI) / 3 - Math.PI / 2;
          const px = Math.cos(a) * s * 0.92;
          const py = Math.sin(a) * s * 0.92;
          i === 0 ? c.moveTo(px, py) : c.lineTo(px, py);
        }
        c.closePath();
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.24, 0, Math.PI * 2);
        c.fill();
        for (let i = 0; i < 3; i++) {
          const a = (i * Math.PI * 2) / 3 - Math.PI / 2;
          c.beginPath();
          c.moveTo(Math.cos(a) * s * 0.34, Math.sin(a) * s * 0.34);
          c.lineTo(Math.cos(a) * s * 0.68, Math.sin(a) * s * 0.68);
          c.stroke();
        }
        break;
      }
      case "magnetobiology-quantum": {
        // Dipole magnetosphere arcs + quantum spin core
        c.beginPath();
        c.arc(-s * 0.45, 0, s * 0.55, -Math.PI * 0.75, Math.PI * 0.75);
        c.stroke();
        c.beginPath();
        c.arc(s * 0.45, 0, s * 0.55, Math.PI * 0.25, Math.PI * 1.75);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.24, 0, Math.PI * 2);
        c.fill();
        break;
      }
      case "spaceflight-omics": {
        // Crisp DNA double helix
        c.beginPath();
        c.moveTo(-s * 0.55, -s * 0.85);
        c.bezierCurveTo(s * 0.75, -s * 0.3, -s * 0.75, s * 0.3, s * 0.55, s * 0.85);
        c.moveTo(s * 0.55, -s * 0.85);
        c.bezierCurveTo(-s * 0.75, -s * 0.3, s * 0.75, s * 0.3, -s * 0.55, s * 0.85);
        c.stroke();
        c.lineWidth = 1.2;
        [-0.45, 0, 0.45].forEach((f) => {
          c.beginPath();
          c.moveTo(-s * 0.3, s * f);
          c.lineTo(s * 0.3, s * f);
          c.stroke();
        });
        break;
      }
      case "single-cell-atlases": {
        // Isometric 3D wireframe cube + glowing nucleus
        const h = s * 0.85;
        c.beginPath();
        c.moveTo(0, -h);
        c.lineTo(h * 0.86, -h * 0.48);
        c.lineTo(h * 0.86, h * 0.48);
        c.lineTo(0, h);
        c.lineTo(-h * 0.86, h * 0.48);
        c.lineTo(-h * 0.86, -h * 0.48);
        c.closePath();
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.28, 0, Math.PI * 2);
        c.fill();
        break;
      }
      case "epigenetics-chromatin": {
        // Chromatin coiled nucleosome loops
        c.beginPath();
        c.arc(-s * 0.38, -s * 0.22, s * 0.42, 0, Math.PI * 2);
        c.stroke();
        c.beginPath();
        c.arc(s * 0.38, s * 0.22, s * 0.42, 0, Math.PI * 2);
        c.stroke();
        c.beginPath();
        c.arc(s * 0.38, -s * 0.36, s * 0.18, 0, Math.PI * 2);
        c.fill();
        break;
      }
      case "circadian-calcium-ros": {
        // Lightning wave inside circular clock arc
        c.beginPath();
        c.moveTo(s * 0.15, -s * 0.9);
        c.lineTo(-s * 0.48, s * 0.05);
        c.lineTo(s * 0.08, s * 0.05);
        c.lineTo(-s * 0.18, s * 0.9);
        c.lineTo(s * 0.52, -s * 0.08);
        c.lineTo(-s * 0.05, -s * 0.08);
        c.closePath();
        c.fill();
        break;
      }
      case "mycoponics-fungi": {
        // Glowing mushroom dome + branching mycelial threads
        c.beginPath();
        c.arc(0, -s * 0.12, s * 0.78, Math.PI, 0);
        c.closePath();
        c.stroke();
        c.beginPath();
        c.moveTo(0, -s * 0.12);
        c.lineTo(0, s * 0.72);
        c.moveTo(0, s * 0.35);
        c.lineTo(-s * 0.55, s * 0.82);
        c.moveTo(0, s * 0.35);
        c.lineTo(s * 0.55, s * 0.82);
        c.stroke();
        break;
      }
      case "regolith-isru": {
        // Lunar crater horizon + bio-dome
        c.beginPath();
        c.arc(0, s * 0.22, s * 0.65, Math.PI, 0);
        c.stroke();
        c.beginPath();
        c.moveTo(-s * 0.95, s * 0.22);
        c.lineTo(s * 0.95, s * 0.22);
        c.stroke();
        c.beginPath();
        c.ellipse(0, s * 0.62, s * 0.58, s * 0.2, 0, 0, Math.PI * 2);
        c.stroke();
        break;
      }
      case "closed-loop-blss": {
        // Dual recycling bio-arrows circle
        c.beginPath();
        c.arc(0, 0, s * 0.72, -Math.PI * 0.85, Math.PI * 0.05);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.72, Math.PI * 0.15, Math.PI * 1.05);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.22, 0, Math.PI * 2);
        c.fill();
        break;
      }
      case "astronaut-health": {
        // Vital pulse heartbeat ECG trace
        c.beginPath();
        c.moveTo(-s * 0.95, 0);
        c.lineTo(-s * 0.42, 0);
        c.lineTo(-s * 0.18, -s * 0.75);
        c.lineTo(s * 0.14, s * 0.72);
        c.lineTo(s * 0.38, -s * 0.25);
        c.lineTo(s * 0.58, 0);
        c.lineTo(s * 0.95, 0);
        c.stroke();
        break;
      }
      case "open-phenomics-ai": {
        // Calibrated optical camera aperture / crosshair lens
        c.beginPath();
        c.arc(0, 0, s * 0.68, 0, Math.PI * 2);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, s * 0.24, 0, Math.PI * 2);
        c.fill();
        [0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2].forEach((a) => {
          c.beginPath();
          c.moveTo(Math.cos(a) * s * 0.52, Math.sin(a) * s * 0.52);
          c.lineTo(Math.cos(a) * s * 0.95, Math.sin(a) * s * 0.95);
          c.stroke();
        });
        break;
      }
      default: {
        // Serious games / orbital star-compass
        c.beginPath();
        for (let i = 0; i < 8; i++) {
          const a = (i * Math.PI) / 4 - Math.PI / 2;
          const rad = i % 2 === 0 ? s * 0.95 : s * 0.38;
          i === 0 ? c.moveTo(Math.cos(a) * rad, Math.sin(a) * rad) : c.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
        }
        c.closePath();
        c.fill();
        break;
      }
    }
    c.restore();
  }

  function drawStarFlare(c, x, y, r, color, alpha) {
    c.save();
    c.globalAlpha = alpha;
    c.fillStyle = color;
    c.beginPath();
    c.moveTo(x, y - r);
    c.quadraticCurveTo(x + r * 0.12, y - r * 0.12, x + r, y);
    c.quadraticCurveTo(x + r * 0.12, y + r * 0.12, x, y + r);
    c.quadraticCurveTo(x - r * 0.12, y + r * 0.12, x - r, y);
    c.quadraticCurveTo(x - r * 0.12, y - r * 0.12, x, y - r);
    c.closePath();
    c.fill();
    c.restore();
  }

  function drawCosmicBackdrop(cx, cy, minDim, isLight) {
    // 1. Rich Celestial Backdrop Gradient
    const bg = ctx.createRadialGradient(cx, cy, minDim * 0.04, cx, cy, Math.max(width, height) * 0.72);
    if (isLight) {
      bg.addColorStop(0, "#fffdf6");
      bg.addColorStop(0.42, "#f8f3e4");
      bg.addColorStop(0.78, "#efe7d3");
      bg.addColorStop(1, "#e3d9c1");
    } else {
      bg.addColorStop(0, "#10213d");
      bg.addColorStop(0.32, "#0b152b");
      bg.addColorStop(0.68, "#070c1c");
      bg.addColorStop(1, "#03060f");
    }
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, width, height);

    // 2. Layered Cosmic Nebula Washes (Sapphire, Emerald-Aurora, Violet-Gold)
    const nebulas = isLight
      ? [
          { x: cx - minDim * 0.28, y: cy - minDim * 0.2, r: minDim * 0.36, col: "rgba(14, 165, 233, 0.07)" },
          { x: cx + minDim * 0.28, y: cy + minDim * 0.16, r: minDim * 0.38, col: "rgba(16, 185, 129, 0.07)" },
          { x: cx + minDim * 0.06, y: cy - minDim * 0.28, r: minDim * 0.3, col: "rgba(168, 85, 247, 0.06)" },
          { x: cx - minDim * 0.22, y: cy + minDim * 0.26, r: minDim * 0.3, col: "rgba(245, 158, 11, 0.07)" }
        ]
      : [
          { x: cx - minDim * 0.26, y: cy - minDim * 0.2, r: minDim * 0.42, col: "rgba(14, 165, 233, 0.14)" },
          { x: cx + minDim * 0.28, y: cy + minDim * 0.14, r: minDim * 0.44, col: "rgba(16, 185, 129, 0.13)" },
          { x: cx + minDim * 0.12, y: cy - minDim * 0.28, r: minDim * 0.35, col: "rgba(139, 92, 246, 0.14)" },
          { x: cx - minDim * 0.2, y: cy + minDim * 0.26, r: minDim * 0.34, col: "rgba(245, 158, 11, 0.10)" }
        ];
    nebulas.forEach((nb) => {
      const g = ctx.createRadialGradient(nb.x, nb.y, 0, nb.x, nb.y, nb.r);
      g.addColorStop(0, nb.col);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, width, height);
    });

    // 3. Multi-Spectral Twinkling Starfield
    stars.forEach((st) => {
      const sx = st.nx * width;
      const sy = st.ny * height;
      const twinkle = pulseEnabled ? 0.65 + 0.35 * Math.sin(animTime * st.speed + st.phase) : 0.85;
      if (isLight) {
        ctx.fillStyle = `rgba(30, 41, 59, ${(st.baseAlpha * 0.22 * twinkle).toFixed(3)})`;
      } else {
        ctx.fillStyle = hexToRgba(st.color, st.baseAlpha * twinkle);
      }
      ctx.beginPath();
      ctx.arc(sx, sy, st.r, 0, Math.PI * 2);
      ctx.fill();
      if (st.sparkle && !isLight) {
        drawStarFlare(ctx, sx, sy, st.r * 3.8, st.color, st.baseAlpha * 0.55 * twinkle);
      }
    });

    // 4. Ornate Celestial Astrolabe Rings, Degree Ticks & Meridian Spokes
    ctx.save();
    const ringLine = isLight ? "rgba(15, 23, 42, 0.14)" : "rgba(148, 163, 184, 0.18)";
    const goldLine = isLight ? "rgba(180, 83, 9, 0.28)" : "rgba(251, 191, 36, 0.26)";

    // Radial compass meridians every 22.5 degrees
    ctx.strokeStyle = isLight ? "rgba(15, 23, 42, 0.06)" : "rgba(148, 163, 184, 0.07)";
    ctx.lineWidth = 1;
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2 - Math.PI / 2;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * minDim * 0.07, cy + Math.sin(a) * minDim * 0.07);
      ctx.lineTo(cx + Math.cos(a) * minDim * 0.485, cy + Math.sin(a) * minDim * 0.485);
      ctx.stroke();
    }

    // Astrolabe outer graduated degree rim
    const rimR = minDim * 0.485;
    ctx.strokeStyle = goldLine;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(cx, cy, rimR, 0, Math.PI * 2);
    ctx.stroke();

    for (let deg = 0; deg < 360; deg += 5) {
      const a = (deg * Math.PI) / 180;
      const major = deg % 30 === 0;
      const len = major ? 7 : 3.2;
      ctx.strokeStyle = major ? goldLine : ringLine;
      ctx.lineWidth = major ? 1.2 : 0.7;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * (rimR - len), cy + Math.sin(a) * (rimR - len));
      ctx.lineTo(cx + Math.cos(a) * rimR, cy + Math.sin(a) * rimR);
      ctx.stroke();
    }

    // 4 Concentric Orbital Guide Tracks
    const trackSpecs = [
      { frac: 0.135, col: goldLine, dash: [2, 4], w: 1.2 },
      { frac: 0.265, col: isLight ? "rgba(2, 132, 199, 0.24)" : "rgba(56, 189, 248, 0.25)", dash: [5, 5], w: 1.2 },
      { frac: 0.375, col: isLight ? "rgba(5, 150, 105, 0.24)" : "rgba(16, 185, 129, 0.24)", dash: [4, 6], w: 1.1 },
      { frac: 0.462, col: ringLine, dash: [3, 6], w: 1.0 }
    ];
    trackSpecs.forEach((tr) => {
      ctx.strokeStyle = tr.col;
      ctx.lineWidth = tr.w;
      ctx.setLineDash(tr.dash);
      ctx.beginPath();
      ctx.arc(cx, cy, minDim * tr.frac, 0, Math.PI * 2);
      ctx.stroke();
    });
    ctx.setLineDash([]);

    // 5. Center CoSE Living Earth-Sun Astrolabe Core Medallion
    const coreR = Math.max(22, minDim * 0.048);
    const coreGlow = ctx.createRadialGradient(cx, cy, 0, cx, cy, coreR * 2.4);
    coreGlow.addColorStop(0, isLight ? "rgba(14, 165, 233, 0.24)" : "rgba(56, 189, 248, 0.32)");
    coreGlow.addColorStop(0.55, isLight ? "rgba(16, 185, 129, 0.12)" : "rgba(16, 185, 129, 0.16)");
    coreGlow.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = coreGlow;
    ctx.beginPath();
    ctx.arc(cx, cy, coreR * 2.4, 0, Math.PI * 2);
    ctx.fill();

    // Rotating subtle orbital telemetry arc around core
    const rot = pulseEnabled ? animTime * 0.35 : 0.4;
    ctx.strokeStyle = isLight ? "rgba(2, 132, 199, 0.5)" : "rgba(56, 189, 248, 0.65)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(cx, cy, coreR + 5, rot, rot + Math.PI * 1.25);
    ctx.stroke();
    ctx.strokeStyle = isLight ? "rgba(217, 119, 6, 0.55)" : "rgba(251, 191, 36, 0.65)";
    ctx.beginPath();
    ctx.arc(cx, cy, coreR + 8.5, -rot * 1.3, -rot * 1.3 + Math.PI * 0.85);
    ctx.stroke();

    // Core medallion sphere
    const sphereGrad = ctx.createRadialGradient(cx - coreR * 0.3, cy - coreR * 0.3, 2, cx, cy, coreR);
    sphereGrad.addColorStop(0, "#38bdf8");
    sphereGrad.addColorStop(0.55, "#0284c7");
    sphereGrad.addColorStop(1, "#0f172a");
    ctx.fillStyle = sphereGrad;
    ctx.beginPath();
    ctx.arc(cx, cy, coreR, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = isLight ? "#b45309" : "#fde047";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Stylized emerald living sprout inside Earth core
    ctx.strokeStyle = "#86efac";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(cx, cy + coreR * 0.45);
    ctx.lineTo(cx, cy - coreR * 0.15);
    ctx.moveTo(cx, cy + coreR * 0.05);
    ctx.quadraticCurveTo(cx - coreR * 0.45, cy - coreR * 0.1, cx - coreR * 0.42, cy - coreR * 0.42);
    ctx.moveTo(cx, cy - coreR * 0.05);
    ctx.quadraticCurveTo(cx + coreR * 0.45, cy - coreR * 0.18, cx + coreR * 0.42, cy - coreR * 0.46);
    ctx.stroke();

    ctx.font = "900 8px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffffff";
    ctx.fillText("CoSE", cx, cy + coreR * 0.62);
    ctx.restore();
  }

  function quadPoint(t, sx, sy, cpx, cpy, tx, ty) {
    const mt = 1 - t;
    return {
      x: mt * mt * sx + 2 * mt * t * cpx + t * t * tx,
      y: mt * mt * sy + 2 * mt * t * cpy + t * t * ty
    };
  }

  function drawConstellation() {
    if (!ctx) return;
    ctx.clearRect(0, 0, width, height);

    const isLight =
      window.CoSEArtEngine && window.CoSEArtEngine.getActiveTheme() === "light";

    const cx = width * 0.5;
    const cy = height * 0.51;
    const minDim = Math.min(width, height);

    drawCosmicBackdrop(cx, cy, minDim, isLight);

    const activeNode = selectedNode || hoveredNode;
    const connected = getConnectedSet(activeNode);
    const nodeById = {};
    nodes.forEach((n) => {
      nodeById[n.id] = n;
    });

    // 1. Curved Quadratic Bezier Constellation Filaments
    const activeCurves = [];
    links.forEach((l, idx) => {
      const s = nodeById[l.source];
      const t = nodeById[l.target];
      if (!s || !t || !visibleLayers[s.type] || !visibleLayers[t.type]) return;

      const isHighlighted =
        activeNode && (l.source === activeNode.id || l.target === activeNode.id);

      // Pull Bezier control point gently toward the astrolabe center for celestial curvature
      const mx = (s.x + t.x) * 0.5;
      const my = (s.y + t.y) * 0.5;
      const pull = l.linkType === "novel" ? 0.14 : 0.22;
      const cpx = mx + (cx - mx) * pull;
      const cpy = my + (cy - my) * pull;

      const strokeCol =
        l.linkType === "novel"
          ? "#fbbf24"
          : l.linkType === "astro"
            ? "#10b981"
            : s.color || "#38bdf8";

      ctx.save();
      ctx.beginPath();
      ctx.moveTo(s.x, s.y);
      ctx.quadraticCurveTo(cpx, cpy, t.x, t.y);

      if (isHighlighted) {
        ctx.strokeStyle = strokeCol;
        ctx.lineWidth = l.linkType === "novel" ? 2.6 : 1.9;
        ctx.globalAlpha = isLight ? 0.88 : 0.9;
        if (!isLight) {
          ctx.shadowColor = strokeCol;
          ctx.shadowBlur = 8;
        }
        ctx.stroke();
        activeCurves.push({ s, t, cpx, cpy, col: strokeCol, phase: (idx * 0.37) % 1 });
      } else {
        ctx.strokeStyle = strokeCol;
        ctx.lineWidth = l.linkType === "novel" ? 1.0 : 0.65;
        ctx.globalAlpha = activeNode ? 0.035 : isLight ? 0.13 : 0.11;
        ctx.stroke();
      }
      ctx.restore();
    });

    // 2. Animated Traveling Data-Photon Sparks Along Active Constellation Arcs
    if (pulseEnabled && activeCurves.length > 0 && activeCurves.length <= 120) {
      ctx.save();
      activeCurves.forEach((cv) => {
        const u = (animTime * 0.42 + cv.phase) % 1;
        const pt = quadPoint(u, cv.s.x, cv.s.y, cv.cpx, cv.cpy, cv.t.x, cv.t.y);
        ctx.fillStyle = isLight ? cv.col : "#ffffff";
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 2.3, 0, Math.PI * 2);
        ctx.fill();
        if (!isLight) {
          ctx.fillStyle = hexToRgba(cv.col, 0.55);
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 5.0, 0, Math.PI * 2);
          ctx.fill();
        }
      });
      ctx.restore();
    }

    // 3. Render Nodes in Back-to-Front Layer Order (Archive -> Manga -> Concepts -> Flagship Novels)
    const drawOrder = ["comic", "astro", "concept", "novel"];
    drawOrder.forEach((layerType) => {
      if (!visibleLayers[layerType]) return;
      nodes.forEach((n) => {
        if (n.type !== layerType) return;
        const isFocused = !activeNode || connected.has(n.id);
        const isActive = Boolean(activeNode && n.id === activeNode.id);

        ctx.save();
        ctx.globalAlpha = isFocused ? 1 : 0.14;

        // Active Halo Glow + Star Flare
        if (isActive) {
          const pulse = pulseEnabled ? 1 + 0.14 * Math.sin(animTime * 4.2) : 1;
          const haloR = (n.radius + 11) * pulse;
          const g = ctx.createRadialGradient(n.x, n.y, n.radius * 0.4, n.x, n.y, haloR);
          g.addColorStop(0, hexToRgba(n.color, 0.65));
          g.addColorStop(1, "rgba(0,0,0,0)");
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.arc(n.x, n.y, haloR, 0, Math.PI * 2);
          ctx.fill();
          drawStarFlare(ctx, n.x, n.y, n.radius * 1.9 * pulse, isLight ? n.color : "#ffffff", 0.72);
        }

        if (n.type === "novel") {
          // Flagship Graphic Novel — Golden-Trimmed Circular AI Cover Medallion!
          const r = isActive ? n.radius + 3 : n.radius;
          const thumb = getThumbnail(n.coverPath);

          // Soft ambient aura
          if (!isLight) {
            const aura = ctx.createRadialGradient(n.x, n.y, r * 0.5, n.x, n.y, r + 7);
            aura.addColorStop(0, hexToRgba(n.accent || "#fbbf24", 0.35));
            aura.addColorStop(1, "rgba(0,0,0,0)");
            ctx.fillStyle = aura;
            ctx.beginPath();
            ctx.arc(n.x, n.y, r + 7, 0, Math.PI * 2);
            ctx.fill();
          }

          ctx.save();
          ctx.beginPath();
          ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
          ctx.clip();
          if (thumb) {
            ctx.drawImage(thumb, n.x - r, n.y - r, r * 2, r * 2);
          } else {
            ctx.fillStyle = n.color;
            ctx.fillRect(n.x - r, n.y - r, r * 2, r * 2);
          }
          ctx.restore();

          // Crisp comic double-ring frame (Gold for Marvel, Cyan-White for Manga)
          ctx.beginPath();
          ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
          ctx.lineWidth = isActive ? 3.2 : 2.2;
          ctx.strokeStyle = n.art_style_family === "marvel" ? "#fbbf24" : "#38bdf8";
          ctx.stroke();

          // Tiny crisp volume badge pip at bottom
          ctx.fillStyle = "#09090b";
          ctx.beginPath();
          ctx.roundRect(n.x - 11, n.y + r - 6, 22, 11, 4);
          ctx.fill();
          ctx.strokeStyle = n.accent || "#fbbf24";
          ctx.lineWidth = 1;
          ctx.stroke();
          ctx.font = "900 7.5px system-ui, sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillStyle = "#ffffff";
          ctx.fillText(`V${String(n.volume).padStart(2, "0")}`, n.x, n.y + r - 0.5);
        } else if (n.type === "concept") {
          // 16 Core Concept Stars — Celestial Medallion + Custom Vector Crest
          const r = isActive ? n.radius + 3 : n.radius;

          // Radiant corona behind star
          const corona = ctx.createRadialGradient(n.x, n.y, r * 0.4, n.x, n.y, r + 9);
          corona.addColorStop(0, hexToRgba(n.color, isLight ? 0.24 : 0.42));
          corona.addColorStop(1, "rgba(0,0,0,0)");
          ctx.fillStyle = corona;
          ctx.beginPath();
          ctx.arc(n.x, n.y, r + 9, 0, Math.PI * 2);
          ctx.fill();

          // Celestial disc fill
          const disc = ctx.createRadialGradient(n.x - r * 0.3, n.y - r * 0.3, 1, n.x, n.y, r);
          if (isLight) {
            disc.addColorStop(0, "#ffffff");
            disc.addColorStop(1, "#f1f5f9");
          } else {
            disc.addColorStop(0, "#1e293b");
            disc.addColorStop(1, "#090d1a");
          }
          ctx.fillStyle = disc;
          ctx.beginPath();
          ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
          ctx.fill();

          // Ornate outer ring + thin inner hairline
          ctx.lineWidth = isActive ? 3.4 : 2.5;
          ctx.strokeStyle = n.color;
          ctx.stroke();

          ctx.beginPath();
          ctx.arc(n.x, n.y, r - 3.5, 0, Math.PI * 2);
          ctx.lineWidth = 0.7;
          ctx.strokeStyle = hexToRgba(n.color, 0.55);
          ctx.stroke();

          // Bespoke crisp vector scientific emblem
          drawConceptEmblem(ctx, n.rawId, n.x, n.y, r, isLight ? n.color : n.color, isLight);

          // Crisp pill tag label offset cleanly below star
          ctx.font = "800 8.8px system-ui, sans-serif";
          const lblW = ctx.measureText(n.shortLabel).width + 10;
          const ly = n.y + r + 9;
          ctx.fillStyle = isLight ? "rgba(255, 253, 246, 0.9)" : "rgba(7, 12, 28, 0.86)";
          ctx.beginPath();
          ctx.roundRect(n.x - lblW / 2, ly - 6.5, lblW, 13, 5);
          ctx.fill();
          ctx.strokeStyle = hexToRgba(n.color, isActive ? 0.95 : 0.45);
          ctx.lineWidth = 0.9;
          ctx.stroke();
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillStyle = isLight ? "#0f172a" : "#f8fafc";
          ctx.fillText(n.shortLabel, n.x, ly + 0.3);
        } else if (n.type === "astro") {
          // Faceted Emerald/Cyan Crystal Gem for 90 AstroBotanical Volumes
          const r = isActive ? n.radius + 3 : n.radius;
          ctx.beginPath();
          ctx.moveTo(n.x, n.y - r);
          ctx.lineTo(n.x + r, n.y);
          ctx.lineTo(n.x, n.y + r);
          ctx.lineTo(n.x - r, n.y);
          ctx.closePath();
          ctx.fillStyle = n.color;
          ctx.fill();
          // Upper facet highlight
          ctx.beginPath();
          ctx.moveTo(n.x, n.y - r);
          ctx.lineTo(n.x + r * 0.55, n.y);
          ctx.lineTo(n.x, n.y);
          ctx.lineTo(n.x - r * 0.55, n.y);
          ctx.closePath();
          ctx.fillStyle = "rgba(255,255,255,0.34)";
          ctx.fill();

          ctx.lineWidth = n.hasAiCover ? 1.5 : 1.0;
          ctx.strokeStyle = n.hasAiCover ? "#fde047" : isLight ? "#064e3b" : "#d1fae5";
          ctx.stroke();

          if (isActive) {
            ctx.font = "800 9px ui-monospace, monospace";
            ctx.textAlign = "center";
            ctx.fillStyle = isLight ? "#064e3b" : "#a7f3d0";
            ctx.fillText(n.accession, n.x, n.y - r - 7);
          }
        } else {
          // Outer Ring: 114 Research Archive Star-Beads
          const r = isActive ? n.radius + 2.8 : n.radius;
          ctx.beginPath();
          ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
          ctx.fillStyle = n.color;
          ctx.fill();
          ctx.lineWidth = isActive ? 2.0 : 1.1;
          ctx.strokeStyle = isLight ? "#0f172a" : "#f8fafc";
          ctx.stroke();

          if (isFocused && activeNode) {
            ctx.font = "800 7px ui-monospace, monospace";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillStyle = "#ffffff";
            ctx.fillText(String(n.issue_number), n.x, n.y + 0.4);
          }
        }

        ctx.restore();
      });
    });

    // 4. Crisp Bottom-Left Legend Strip
    ctx.save();
    const legTxt = "⚡ Core: 10 Flagship Novels   ✦ Ring 1: 16 Concepts   ◆ Ring 2: 90 NASA OSDR Manga (Gold rim = AI Cover)   ● Outer: 114 Archive Issues";
    ctx.font = "700 10.2px system-ui, sans-serif";
    const legW = Math.min(width - 24, ctx.measureText(legTxt).width + 18);
    ctx.fillStyle = isLight ? "rgba(255, 253, 246, 0.88)" : "rgba(7, 12, 28, 0.78)";
    ctx.beginPath();
    ctx.roundRect(12, height - 28, legW, 20, 7);
    ctx.fill();
    ctx.strokeStyle = isLight ? "rgba(15, 23, 42, 0.14)" : "rgba(148, 163, 184, 0.22)";
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.fillStyle = isLight ? "#334155" : "#cbd5e1";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(legTxt, 21, height - 18);
    ctx.restore();

    // 5. Floating Live Star-Card Tooltip on Hover
    if (hoveredNode && visibleLayers[hoveredNode.type]) {
      drawHoverTooltip(hoveredNode, isLight);
    }
  }

  function drawHoverTooltip(n, isLight) {
    const hasThumb = Boolean(n.coverPath);
    const thumb = hasThumb ? getThumbnail(n.coverPath) : null;
    const cardW = hasThumb ? 236 : 216;
    const cardH = hasThumb ? 72 : 54;

    let tx = n.x + n.radius + 14;
    let ty = n.y - cardH / 2;
    if (tx + cardW > width - 12) tx = n.x - n.radius - cardW - 14;
    if (ty < 42) ty = 42;
    if (ty + cardH > height - 36) ty = height - 36 - cardH;

    ctx.save();
    ctx.fillStyle = isLight ? "rgba(255, 253, 246, 0.96)" : "rgba(11, 17, 32, 0.95)";
    ctx.strokeStyle = n.color || "#38bdf8";
    ctx.lineWidth = 1.6;
    ctx.shadowColor = "rgba(0,0,0,0.35)";
    ctx.shadowBlur = 14;
    ctx.beginPath();
    ctx.roundRect(tx, ty, cardW, cardH, 10);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();

    let textX = tx + 11;
    if (hasThumb) {
      const tw = 42;
      const th = 56;
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(tx + 8, ty + 8, tw, th, 6);
      ctx.clip();
      if (thumb) {
        ctx.drawImage(thumb, tx + 8, ty + 8, tw, th);
      } else {
        ctx.fillStyle = n.color;
        ctx.fillRect(tx + 8, ty + 8, tw, th);
      }
      ctx.restore();
      textX = tx + 58;
    }

    const maxChars = hasThumb ? 25 : 29;
    const trim = (s) => (s && s.length > maxChars ? s.slice(0, maxChars - 1) + "…" : s || "");

    const eyebrow =
      n.type === "novel"
        ? `FLAGSHIP NOVEL · ${n.art_style_family.toUpperCase()}`
        : n.type === "concept"
          ? `CORE CONCEPT · ${n.ngss}`
          : n.type === "astro"
            ? `OSDR MANGA · ${n.accession}`
            : `ARCHIVE ISSUE #${n.issue_number}`;

    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.font = "800 8.5px system-ui, sans-serif";
    ctx.fillStyle = n.color || "#38bdf8";
    ctx.fillText(trim(eyebrow), textX, ty + 10);

    ctx.font = "800 11px system-ui, sans-serif";
    ctx.fillStyle = isLight ? "#0f172a" : "#f8fafc";
    ctx.fillText(trim(n.label), textX, ty + 24);

    ctx.font = "600 9.2px system-ui, sans-serif";
    ctx.fillStyle = isLight ? "#475569" : "#94a3b8";
    const sub =
      n.type === "novel"
        ? n.subtitle
        : n.type === "concept"
          ? "Click star to inspect linked volumes"
          : n.type === "astro"
            ? `${n.world} · ${n.study_domain || "Space Biology"}`
            : n.series_title;
    ctx.fillText(trim(sub), textX, ty + 40);
    ctx.restore();
  }

  function findNodeAt(mx, my) {
    // Hit-test front-to-back: novel -> concept -> astro -> comic
    const priority = ["novel", "concept", "astro", "comic"];
    for (const layerType of priority) {
      if (!visibleLayers[layerType]) continue;
      for (let i = nodes.length - 1; i >= 0; i--) {
        const n = nodes[i];
        if (n.type !== layerType) continue;
        const dx = mx - n.x;
        const dy = my - n.y;
        const pad = n.type === "astro" || n.type === "comic" ? 4.5 : 5.5;
        if (dx * dx + dy * dy <= (n.radius + pad) * (n.radius + pad)) {
          return n;
        }
      }
    }
    return null;
  }

  function onPointerMove(e) {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    pointerPos = { x: mx, y: my, inside: true };

    if (draggingNode) {
      draggingNode.x = Math.max(24, Math.min(width - 24, mx));
      draggingNode.y = Math.max(46, Math.min(height - 36, my));
      if (!pulseEnabled) drawConstellation();
      return;
    }

    const hit = findNodeAt(mx, my);
    if (hit !== hoveredNode) {
      hoveredNode = hit;
      canvas.style.cursor = hit ? "pointer" : "default";
      if (!selectedNode) {
        updateInspector(hoveredNode);
      }
      if (!pulseEnabled) drawConstellation();
    }
  }

  function onPointerLeave() {
    pointerPos.inside = false;
    if (hoveredNode) {
      hoveredNode = null;
      canvas.style.cursor = "default";
      if (!selectedNode) updateInspector(null);
      if (!pulseEnabled) drawConstellation();
    }
  }

  function onPointerDown(e) {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const hit = findNodeAt(mx, my);

    if (hit) {
      selectedNode = hit;
      draggingNode = hit;
      updateInspector(hit);
      highlightActiveConceptPill(hit.type === "concept" ? hit.rawId : null);
    } else {
      selectedNode = null;
      updateInspector(null);
      highlightActiveConceptPill(null);
    }
    drawConstellation();
  }

  function onPointerUp() {
    draggingNode = null;
  }

  function highlightActiveConceptPill(conceptId) {
    const shelf = document.getElementById("constellation-concept-pills");
    if (!shelf) return;
    shelf.querySelectorAll("[data-concept-id]").forEach((btn) => {
      btn.classList.toggle("active", Boolean(conceptId && btn.getAttribute("data-concept-id") === conceptId));
    });
  }

  function selectConceptById(conceptId) {
    const target = nodes.find((n) => n.id === "concept:" + conceptId);
    if (target) {
      visibleLayers.concept = true;
      selectedNode = target;
      updateInspector(target);
      highlightActiveConceptPill(conceptId);
      drawConstellation();
    }
  }

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function updateInspector(node) {
    const box = document.getElementById("constellation-inspector");
    if (!box) return;
    const data = window.COSE_COMICS_DATA;
    const level = (window.CoSEReader && window.CoSEReader.getCurrentLevel()) || "ms";

    if (!node) {
      const novelCount = nodes.filter((n) => n.type === "novel").length;
      const astroCount = nodes.filter((n) => n.type === "astro").length;
      const comicCount = nodes.filter((n) => n.type === "comic").length;
      box.innerHTML = `
        <div class="inspector-empty celestial-empty">
          <div class="celestial-orb-badge">✦ CELESTIAL STAR-ATLAS v3 ✦</div>
          <h3>🌌 Unified Space Biology Knowledge Orrery</h3>
          <p>Explore how <strong>${novelCount} Flagship Graphic Novels</strong> (inner cover medallions), <strong>16 Core Concept Stars</strong> (custom scientific crests), <strong>${astroCount} NASA OSDR Manga Volumes</strong> (emerald crystal gems), and <strong>${comicCount} Open-Source Research Issues</strong> weave together into one living universe!</p>
          <div class="inspector-tips-grid">
            <div class="itip"><strong>Click any Star</strong><span>Lock its glowing constellation threads &amp; open directly in the reader</span></div>
            <div class="itip"><strong>Drag any Node</strong><span>Reshape orbital threads live or export a high-res PNG star-chart</span></div>
          </div>
        </div>
      `;
      return;
    }

    if (node.type === "novel") {
      const conceptObjs = data.concepts.filter((c) => node.concepts.includes(c.id));
      const thumbHtml = node.coverPath
        ? `<img class="inspector-cover-thumb" src="${esc(node.coverPath)}" alt="${esc(node.label)} cover" loading="lazy">`
        : "";
      box.innerHTML = `
        <div class="inspector-card">
          <div class="inspector-hero-row">
            ${thumbHtml}
            <div class="inspector-header" style="border-left: 4px solid ${node.color}; margin-bottom:0;">
              <span class="inspector-badge" style="background:${node.color}">⚡ FLAGSHIP VOL ${String(node.volume).padStart(2, "0")} · ${esc(node.art_style_family.toUpperCase())}</span>
              <h3>${esc(node.label.replace(/^Vol\.\s*\d+:\s*/, ""))}</h3>
              <p class="inspector-sub"><strong>${esc(node.subtitle)}</strong> — ${esc(node.art_style_label)}</p>
              <p class="inspector-sub">🌐 ${esc(node.worlds.join(" · "))} · 🎭 ${esc(node.perspectives.join(" + "))}</p>
            </div>
          </div>
          <blockquote class="inspector-quote">“${esc(node.take_home)}”</blockquote>
          <div class="inspector-actions">
            <button class="btn-primary" data-open-novel="${esc(node.rawId)}">📖 Launch 6-Page Graphic Novel</button>
          </div>
          <h4>✦ Connected Core Concept Stars (${conceptObjs.length}):</h4>
          <div class="inspector-concept-pills">
            ${conceptObjs
              .map(
                (co) => `
                <button class="concept-pill-btn" data-select-concept="${co.id}" style="border-color:${co.color}">
                  ${co.emoji} ${esc(co.name)}
                </button>
              `
              )
              .join("")}
          </div>
        </div>
      `;
    } else if (node.type === "concept") {
      const connectedNovels = nodes.filter((n) => n.type === "novel" && n.concepts.includes(node.rawId));
      const connectedComics = data.comics.filter((c) => c.concepts.includes(node.rawId));
      const connectedAstro = nodes.filter((n) => n.type === "astro" && n.concepts.includes(node.rawId));
      const levelText = node[level] || node.ms;
      box.innerHTML = `
        <div class="inspector-card">
          <div class="inspector-header" style="border-left: 4px solid ${node.color}">
            <span class="inspector-badge" style="background:${node.color}">${node.emoji} ${esc(node.shortLabel)}</span>
            <span class="inspector-ngss">NGSS: ${esc(node.ngss)}</span>
            <h3>${esc(node.label)}</h3>
            <p>${esc(levelText)}</p>
          </div>
          ${
            connectedNovels.length
              ? `
            <h4>⚡ Connected Flagship Graphic Novels (${connectedNovels.length}):</h4>
            <div class="inspector-novel-strip">
              ${connectedNovels
                .map(
                  (nv) => `
                  <button class="inspector-novel-card" data-open-novel="${esc(nv.rawId)}" style="--nv-col:${nv.color}">
                    ${nv.coverPath ? `<img src="${esc(nv.coverPath)}" alt="${esc(nv.label)}" loading="lazy">` : ""}
                    <div>
                      <strong>Vol. ${String(nv.volume).padStart(2, "0")}: ${esc(nv.label.replace(/^Vol\.\s*\d+:\s*/, ""))}</strong>
                      <span>${esc(nv.subtitle)} →</span>
                    </div>
                  </button>
                `
                )
                .join("")}
            </div>
          `
              : ""
          }
          ${
            connectedAstro.length
              ? `
            <h4>🌱 Connected AstroBotanical Manga Volumes (${connectedAstro.length}):</h4>
            <div class="inspector-comic-list">
              ${connectedAstro
                .map(
                  (a) => `
                  <button class="inspector-comic-btn" data-open-astro-vol="${a.volume}">
                    <span class="ic-num" style="background:#059669">${esc(a.accession)}</span>
                    <span class="ic-title">Vol ${String(a.volume).padStart(2, "0")}: ${esc(a.label.replace(/^Vol \d+:\s*/, ""))}</span>
                    <span class="ic-go">Read →</span>
                  </button>
                `
                )
                .join("")}
            </div>
          `
              : ""
          }
          <h4>📚 Connected Research Archive Comics (${connectedComics.length} Issues):</h4>
          <div class="inspector-comic-list">
            ${connectedComics
              .map(
                (c) => `
                <button class="inspector-comic-btn" data-open-comic="${esc(c.id)}">
                  <span class="ic-num" style="background:${c.series_color}">#${c.issue_number}</span>
                  <span class="ic-title">${c.emoji} ${esc(c.title)}</span>
                  <span class="ic-go">Read →</span>
                </button>
              `
              )
              .join("")}
          </div>
        </div>
      `;
    } else if (node.type === "astro") {
      const conceptObjs = data.concepts.filter((c) => node.concepts.includes(c.id));
      const thumbHtml = node.coverPath
        ? `<img class="inspector-cover-thumb" src="${esc(node.coverPath)}" alt="${esc(node.label)} cover" loading="lazy">`
        : "";
      box.innerHTML = `
        <div class="inspector-card">
          <div class="inspector-hero-row">
            ${thumbHtml}
            <div class="inspector-header" style="border-left: 4px solid #10b981; margin-bottom:0;">
              <span class="inspector-badge" style="background:#059669">🌱 VOL ${String(node.volume).padStart(2, "0")} · ${esc(node.accession)}</span>
              <h3>${esc(node.label.replace(/^Vol \d+:\s*/, ""))}</h3>
              <p class="inspector-sub"><strong>Official NASA Study:</strong> ${esc(node.official_title)}</p>
              <p class="inspector-sub">${esc(node.world)} · ${esc(node.hardware)}${node.sample_count ? ` · 🧪 ${node.sample_count} samples` : ""}</p>
            </div>
          </div>
          <div class="inspector-actions">
            <button class="btn-primary" data-open-astro-vol="${node.volume}">📖 Open 32-Page Manga Volume</button>
            <a class="btn-secondary" href="${esc(node.osdr_url)}" target="_blank" rel="noopener">🚀 NASA OSDR Study ↗</a>
          </div>
          <h4>✦ Connected Scientific Concepts:</h4>
          <div class="inspector-concept-pills">
            ${conceptObjs
              .map(
                (co) => `
                <button class="concept-pill-btn" data-select-concept="${co.id}" style="border-color:${co.color}">
                  ${co.emoji} ${esc(co.name)}
                </button>
              `
              )
              .join("")}
          </div>
        </div>
      `;
    } else {
      const comic = data.comics.find((c) => c.id === node.rawId);
      if (!comic) return;
      const conceptObjs = data.concepts.filter((c) => comic.concepts.includes(c.id));
      box.innerHTML = `
        <div class="inspector-card">
          <div class="inspector-header" style="border-left: 4px solid ${comic.series_color}">
            <span class="inspector-badge" style="background:${comic.series_color}">Issue #${comic.issue_number} · ${esc(comic.series_title)}</span>
            <h3>${comic.emoji} ${esc(comic.comic_title)}</h3>
            <p class="inspector-sub">Project: <strong>${esc(comic.title)}</strong> (${esc(comic.metric_badge)})</p>
            <blockquote class="inspector-quote">“${esc(comic.take_home)}”</blockquote>
            <div class="inspector-actions">
              <button class="btn-primary" data-open-comic="${esc(comic.id)}">📖 Open 5-Panel Comic Issue</button>
              <a class="btn-secondary" href="${esc(comic.url)}" target="_blank" rel="noopener">🚀 Launch Live Tool</a>
            </div>
          </div>
          <h4>✦ Connecting Concepts in This Comic:</h4>
          <div class="inspector-concept-pills">
            ${conceptObjs
              .map(
                (co) => `
                <button class="concept-pill-btn" data-select-concept="${co.id}" style="border-color:${co.color}">
                  ${co.emoji} ${esc(co.name)}
                </button>
              `
              )
              .join("")}
          </div>
        </div>
      `;
    }

    box.querySelectorAll("[data-open-novel]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nid = btn.getAttribute("data-open-novel");
        if (nid && window.CoSEGraphicNovels && typeof window.CoSEGraphicNovels.openNovel === "function") {
          window.CoSEGraphicNovels.openNovel(nid, 1);
        }
      });
    });
    box.querySelectorAll("[data-open-comic]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (onOpenComicCallback) onOpenComicCallback(btn.getAttribute("data-open-comic"));
      });
    });
    box.querySelectorAll("[data-open-astro-vol]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const vNum = Number(btn.getAttribute("data-open-astro-vol"));
        if (vNum && window.AstroBotanicaReader && typeof window.AstroBotanicaReader.openVolume === "function") {
          window.AstroBotanicaReader.openVolume(vNum, 1);
        }
      });
    });
    box.querySelectorAll("[data-select-concept]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectConceptById(btn.getAttribute("data-select-concept"));
      });
    });
  }

  function renderConceptShelf(data) {
    const shelf = document.getElementById("constellation-concept-pills");
    if (!shelf || !data) return;
    shelf.innerHTML = data.concepts
      .map((c) => {
        const comicCount = data.comics.filter((cm) => cm.concepts.includes(c.id)).length;
        const astroCount = nodes.filter((n) => n.type === "astro" && n.concepts.includes(c.id)).length;
        const novelCount = nodes.filter((n) => n.type === "novel" && n.concepts.includes(c.id)).length;
        return `
          <button class="constellation-pill" data-concept-id="${c.id}" style="--c-color:${c.color}">
            <span>${c.emoji} ${esc(c.tag)}</span>
            <span class="cp-count">${comicCount + astroCount + novelCount}</span>
          </button>
        `;
      })
      .join("");

    shelf.querySelectorAll("[data-concept-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectConceptById(btn.getAttribute("data-concept-id"));
      });
    });
  }

  window.CoSEConstellation = {
    initConstellation,
    selectConceptById,
    resizeCanvas,
    drawConstellation
  };
})();
