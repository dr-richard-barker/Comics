/**
 * ASTRO-BOTANICA: ZERO-G ROOTS — Flagship + Seinen Multi-Layout Comic Art Studio (v3)
 *
 * Renders:
 *  1. High-craft Seinen Manga Tankobon Covers (900x1200) via renderMangaCover(volume)
 *  2. Dynamic 1400x788 Interior Spreads via renderMangaPageSpread(volume, page) driven by:
 *     - 5 Distinct Layout Modes:
 *         * "splash"       — Full-bleed 1400x788 Flagship widescreen comic plate
 *         * "split-2"      — Bold 2-panel side-by-side comic duel
 *         * "manga-3-wide" — Wide panoramic top cinema panel + 2 bottom action panels
 *         * "manga-3-tall" — Tall left hero panel + 2 stacked right panels
 *         * "infographic"  — Pages 31–32 Quantitative OSDR Debrief & Synthesis Spread
 *     - 14 Bespoke Scene Archetypes with expressive Astronauts, Space Botanists, Gene Sentinels,
 *       Launch Vehicles, Parabolic Jets, Centrifuges, Regolith Horizons, Subcellular Cutaways,
 *       and Multi-Omics Consoles.
 *     - Strict <clipPath> isolation and negative-space awareness so HTML caption boxes,
 *       rotated SFX stamps, and speaker-colored speech balloons never collide with focal art.
 */
(function () {
  "use strict";

  function seeded(seed) {
    let s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () {
      s = (s * 16807) % 2147483647;
      return (s - 1) / 2147483646;
    };
  }

  function hashStr(str) {
    let h = 2166136261;
    const s = String(str || "");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return Math.abs(h);
  }

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function trunc(str, max) {
    const s = String(str || "").trim();
    if (s.length <= max) return s;
    return s.slice(0, max - 1).trimEnd() + "…";
  }

  function getPalette(volume) {
    const world = volume.world || "ISS";
    const domain = (volume.study_domain || "").toLowerCase();

    if (domain.includes("radiation")) {
      return { accent: "#a855f7", accent2: "#38bdf8", glow: "#c084fc", warm: "#fb7185", bgTop: "#090614", bgBot: "#180b2c", tag: "RADIATION" };
    }
    if (domain.includes("epigenet") || domain.includes("methyl")) {
      return { accent: "#38bdf8", accent2: "#a855f7", glow: "#7dd3fc", warm: "#34d399", bgTop: "#050b16", bgBot: "#0e1a32", tag: "EPIGENOME" };
    }
    if (world === "Moon") {
      return { accent: "#f59e0b", accent2: "#38bdf8", glow: "#fcd34d", warm: "#34d399", bgTop: "#06080d", bgBot: "#151823", tag: "LUNAR REGOLITH" };
    }
    if (world === "Mars") {
      return { accent: "#f97316", accent2: "#fb7185", glow: "#fdba74", warm: "#38bdf8", bgTop: "#140907", bgBot: "#2a120b", tag: "MARS ANALOG" };
    }
    if (world === "Polar Analog") {
      return { accent: "#22d3ee", accent2: "#34d399", glow: "#67e8f9", warm: "#f472b6", bgTop: "#04111a", bgBot: "#0b2234", tag: "ANTARCTICA" };
    }
    if (world === "Suborbital") {
      return { accent: "#f43f5e", accent2: "#38bdf8", glow: "#fda4af", warm: "#fbbf24", bgTop: "#090714", bgBot: "#1e102a", tag: "PARABOLIC 0G" };
    }
    if (domain.includes("light") || domain.includes("photo")) {
      return { accent: "#ec4899", accent2: "#38bdf8", glow: "#f472b6", warm: "#34d399", bgTop: "#0c0716", bgBot: "#210d2e", tag: "PHOTOBIOLOGY" };
    }
    return { accent: "#10b981", accent2: "#38bdf8", glow: "#34d399", warm: "#fbbf24", bgTop: "#040b10", bgBot: "#0b1e24", tag: "ZERO-G BOTANY" };
  }

  function buildDefs(uid, pal) {
    return `
      <defs>
        <pattern id="dots-${uid}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <circle cx="2" cy="2" r="1.2" fill="#000" />
          <circle cx="6" cy="6" r="1.2" fill="#000" />
        </pattern>
        <pattern id="dots-light-${uid}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <circle cx="2" cy="2" r="1.1" fill="#ffffff" opacity="0.2" />
          <circle cx="6" cy="6" r="1.1" fill="#ffffff" opacity="0.2" />
        </pattern>
        <pattern id="grid-hud-${uid}" width="24" height="24" patternUnits="userSpaceOnUse">
          <path d="M 24 0 L 0 0 0 24" fill="none" stroke="${pal.accent2}" stroke-width="0.6" opacity="0.16" />
        </pattern>
        <linearGradient id="sky-${uid}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="${pal.bgTop}" />
          <stop offset="100%" stop-color="${pal.bgBot}" />
        </linearGradient>
        <linearGradient id="visor-${uid}" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#fde047" />
          <stop offset="50%" stop-color="#f59e0b" />
          <stop offset="100%" stop-color="#0284c7" />
        </linearGradient>
        <linearGradient id="plume-${uid}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#ffffff" />
          <stop offset="35%" stop-color="#fde047" />
          <stop offset="75%" stop-color="#f97316" />
          <stop offset="100%" stop-color="#ef4444" stop-opacity="0" />
        </linearGradient>
        <radialGradient id="glow-${uid}" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="${pal.accent}" stop-opacity="0.58" />
          <stop offset="55%" stop-color="${pal.accent2}" stop-opacity="0.2" />
          <stop offset="100%" stop-color="${pal.accent}" stop-opacity="0" />
        </radialGradient>
        <radialGradient id="earth-${uid}" cx="50%" cy="15%" r="85%">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.96" />
          <stop offset="42%" stop-color="#0284c7" stop-opacity="0.74" />
          <stop offset="100%" stop-color="#020617" stop-opacity="1" />
        </radialGradient>
        <pattern id="hatch-${uid}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)">
          <line x1="0" y1="0" x2="0" y2="10" stroke="#ffffff" stroke-width="0.9" opacity="0.08" />
        </pattern>
        <pattern id="dense-${uid}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <circle cx="3" cy="3" r="1.4" fill="#09090b" opacity="0.34" />
        </pattern>
        <linearGradient id="cel-shade-${uid}" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="${pal.glow}" stop-opacity="0.14" />
          <stop offset="48%" stop-color="#000000" stop-opacity="0" />
          <stop offset="100%" stop-color="#020617" stop-opacity="0.46" />
        </linearGradient>
        <radialGradient id="rim-light-${uid}" cx="24%" cy="22%" r="78%">
          <stop offset="0%" stop-color="${pal.glow}" stop-opacity="0.22" />
          <stop offset="55%" stop-color="${pal.accent2}" stop-opacity="0.05" />
          <stop offset="100%" stop-color="#000000" stop-opacity="0" />
        </radialGradient>
        <radialGradient id="vignette-${uid}" cx="50%" cy="46%" r="68%">
          <stop offset="55%" stop-color="#000000" stop-opacity="0" />
          <stop offset="100%" stop-color="#020617" stop-opacity="0.58" />
        </radialGradient>
        <linearGradient id="scrim-bot-${uid}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#020617" stop-opacity="0" />
          <stop offset="68%" stop-color="#020617" stop-opacity="0.18" />
          <stop offset="100%" stop-color="#020617" stop-opacity="0.78" />
        </linearGradient>
      </defs>
    `;
  }

  function renderComicSFX(x, y, text, color, rot) {
    return `
      <g transform="translate(${x}, ${y}) rotate(${rot || -9})" pointer-events="none">
        <text x="0" y="0" font-family="'Impact', 'Arial Black', system-ui, sans-serif" font-size="22" font-weight="900" letter-spacing="1.4" fill="${color || "#fde047"}" stroke="#09090b" stroke-width="6" paint-order="stroke" text-anchor="middle">${esc(text)}</text>
        <text x="-1.5" y="-1.5" font-family="'Impact', 'Arial Black', system-ui, sans-serif" font-size="22" font-weight="900" letter-spacing="1.4" fill="#ffffff" opacity="0.28" text-anchor="middle">${esc(text)}</text>
      </g>
    `;
  }

  function renderStarfield(W, H, count, seed) {
    const r = seeded(seed + 77);
    const stars = [];
    for (let i = 0; i < count; i++) {
      const x = (r() * W).toFixed(1);
      const y = (r() * H).toFixed(1);
      const rad = (0.6 + r() * 1.9).toFixed(1);
      const op = (0.25 + r() * 0.72).toFixed(2);
      stars.push(`<circle cx="${x}" cy="${y}" r="${rad}" fill="#ffffff" opacity="${op}" />`);
    }
    return stars.join("");
  }

  function renderKirbyKrackle(cx, cy, radius, count, seed, color) {
    const r = seeded(seed + 313);
    const dots = [];
    for (let i = 0; i < count; i++) {
      const ang = r() * Math.PI * 2;
      const dist = radius * (0.25 + r() * 0.85);
      const x = (cx + Math.cos(ang) * dist).toFixed(1);
      const y = (cy + Math.sin(ang) * dist).toFixed(1);
      const rad = (3 + r() * 9).toFixed(1);
      dots.push(`<circle cx="${x}" cy="${y}" r="${rad}" fill="#09090b" stroke="${color}" stroke-width="1.6" opacity="0.85" />`);
    }
    return dots.join("");
  }

  function renderClippedSpeedLines(W, H, cx, cy, count, seed, color, minR) {
    const r = seeded(seed + 13);
    const lines = [];
    const maxR = Math.hypot(W, H);
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * 2 * Math.PI + (r() - 0.5) * 0.04;
      const r1 = (minR || 110) + r() * 75;
      const x1 = cx + Math.cos(angle) * r1;
      const y1 = cy + Math.sin(angle) * r1;
      const x2 = cx + Math.cos(angle) * maxR;
      const y2 = cy + Math.sin(angle) * maxR;
      const sw = (0.6 + r() * 2.1).toFixed(1);
      lines.push(
        `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${color || "#09090b"}" stroke-width="${sw}" opacity="${(0.24 + r() * 0.44).toFixed(2)}" />`
      );
    }
    return lines.join("");
  }

  function renderWorldBackdrop(world, W, H, uid, pal, seed) {
    const stars = renderStarfield(W, H * 0.74, 44, seed);

    if (world === "Moon") {
      return `
        <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
        ${stars}
        <g transform="translate(${W * 0.76}, ${H * 0.28})">
          <circle r="${Math.min(W, H) * 0.14}" fill="url(#earth-${uid})" stroke="#7dd3fc" stroke-width="2" />
          <path d="M -32,-14 Q -8,-34 24,-18 Q 38,4 10,26 Q -20,14 -32,-14 Z" fill="#ffffff" opacity="0.55" />
          <circle r="${Math.min(W, H) * 0.14 + 11}" fill="none" stroke="#38bdf8" stroke-width="1" stroke-dasharray="4 4" opacity="0.5" />
        </g>
        <path d="M 0,${H * 0.68} L ${W * 0.18},${H * 0.61} L ${W * 0.36},${H * 0.66} L ${W * 0.58},${H * 0.59} L ${W * 0.82},${H * 0.65} L ${W},${H * 0.61} L ${W},${H} L 0,${H} Z" fill="#18181b" stroke="#e4e4e7" stroke-width="2" />
        <path d="M 0,${H * 0.74} Q ${W * 0.5},${H * 0.66} ${W},${H * 0.76} L ${W},${H} L 0,${H} Z" fill="#09090b" />
        <ellipse cx="${W * 0.26}" cy="${H * 0.82}" rx="${W * 0.14}" ry="${H * 0.035}" fill="none" stroke="#a1a1aa" stroke-width="2" opacity="0.65" />
      `;
    }

    if (world === "Mars") {
      return `
        <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
        ${stars}
        <circle cx="${W * 0.22}" cy="${H * 0.24}" r="13" fill="#fed7aa" stroke="#fb923c" stroke-width="2" opacity="0.82" />
        <circle cx="${W * 0.30}" cy="${H * 0.19}" r="6.5" fill="#fdba74" opacity="0.6" />
        <path d="M 0,${H * 0.62} L ${W * 0.14},${H * 0.54} L ${W * 0.32},${H * 0.54} L ${W * 0.42},${H * 0.64} L ${W * 0.68},${H * 0.58} L ${W * 0.84},${H * 0.52} L ${W},${H * 0.58} L ${W},${H} L 0,${H} Z" fill="#431407" stroke="#fb923c" stroke-width="1.8" />
        <path d="M 0,${H * 0.74} Q ${W * 0.4},${H * 0.64} ${W},${H * 0.76} L ${W},${H} L 0,${H} Z" fill="#1c0a05" />
        <path d="M ${W * 0.12},${H} A ${W * 0.38} ${H * 0.36} 0 0 1 ${W * 0.88},${H}" fill="none" stroke="${pal.accent}" stroke-width="2" stroke-dasharray="10 6" opacity="0.45" />
      `;
    }

    if (world === "Polar Analog") {
      return `
        <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
        ${stars}
        <path d="M 0,${H * 0.24} Q ${W * 0.3},${H * 0.12} ${W * 0.6},${H * 0.26} T ${W},${H * 0.18}" fill="none" stroke="#34d399" stroke-width="16" opacity="0.24" />
        <path d="M 0,${H * 0.27} Q ${W * 0.35},${H * 0.16} ${W * 0.65},${H * 0.29} T ${W},${H * 0.21}" fill="none" stroke="#22d3ee" stroke-width="5" opacity="0.52" />
        <path d="M 0,${H * 0.72} L ${W * 0.3},${H * 0.65} L ${W * 0.62},${H * 0.71} L ${W},${H * 0.63} L ${W},${H} L 0,${H} Z" fill="#0f172a" stroke="#67e8f9" stroke-width="2" />
      `;
    }

    if (world === "Suborbital") {
      return `
        <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
        ${stars}
        <path d="M ${W * 0.06},${H * 0.78} Q ${W * 0.5},${H * 0.08} ${W * 0.94},${H * 0.78}" fill="none" stroke="${pal.accent}" stroke-width="3" stroke-dasharray="10 6" opacity="0.8" />
        <path d="M 0,${H * 0.82} Q ${W * 0.5},${H * 0.70} ${W},${H * 0.82} L ${W},${H} L 0,${H} Z" fill="url(#earth-${uid})" opacity="0.85" />
      `;
    }

    if (world === "Ground Analog") {
      return `
        <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
        <rect width="${W}" height="${H}" fill="url(#grid-hud-${uid})" />
        <circle cx="${W * 0.5}" cy="${H * 0.5}" r="${Math.min(W, H) * 0.40}" fill="none" stroke="${pal.accent}" stroke-width="1.8" stroke-dasharray="8 6" opacity="0.45" />
      `;
    }

    // Default: ISS Orbital Cupola & Glowing Sapphire Earth Limb
    return `
      <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
      ${stars}
      <path d="M -20,${H * 0.76} Q ${W * 0.5},${H * 0.54} ${W + 20},${H * 0.78} L ${W + 20},${H + 20} L -20,${H + 20} Z" fill="url(#earth-${uid})" />
      <path d="M -20,${H * 0.76} Q ${W * 0.5},${H * 0.54} ${W + 20},${H * 0.78}" fill="none" stroke="#bae6fd" stroke-width="4.5" opacity="0.88" />
      <polygon points="${W * 0.09},${H * 0.08} ${W * 0.91},${H * 0.08} ${W * 0.97},${H * 0.52} ${W * 0.86},${H * 0.92} ${W * 0.14},${H * 0.92} ${W * 0.03},${H * 0.52}" fill="none" stroke="#334155" stroke-width="9" opacity="0.62" />
    `;
  }

  /* ============================================================================
   * EXPRESSIVE CHARACTER & BOTANICAL RIGS (Flagship Graphic Novel Quality)
   * ============================================================================ */

  function renderAstronautRig(uid, pal, scale, pose) {
    const sc = scale || 1;
    const armRight = pose === "fixation"
      ? `<path d="M 38,-18 Q 84,-28 106,-8" fill="none" stroke="#f8fafc" stroke-width="18" stroke-linecap="round" />
         <path d="M 38,-18 Q 84,-28 106,-8" fill="none" stroke="#09090b" stroke-width="3" stroke-linecap="round" />
         <circle cx="110" cy="-6" r="12" fill="#38bdf8" stroke="#09090b" stroke-width="3" />`
      : `<path d="M 38,-16 Q 76,6 92,-24" fill="none" stroke="#f8fafc" stroke-width="18" stroke-linecap="round" />
         <circle cx="95" cy="-28" r="11" fill="#e2e8f0" stroke="#09090b" stroke-width="3" />`;

    return `
      <g transform="scale(${sc})">
        <!-- PLSS Life Support Backpack -->
        <rect x="-52" y="-62" width="104" height="118" rx="14" fill="#334155" stroke="#09090b" stroke-width="4" />
        <circle cx="-38" cy="-48" r="5" fill="#34d399" />
        <circle cx="38" cy="-48" r="5" fill="#38bdf8" />
        <!-- Cel-Shaded Torso IVA/EVA Space Suit -->
        <path d="M -44,68 L -38,-28 Q 0,-42 38,-28 L 44,68 Z" fill="#f8fafc" stroke="#09090b" stroke-width="4" />
        <path d="M 14,-30 L 38,-28 L 44,68 L 18,68 Z" fill="#cbd5e1" opacity="0.65" />
        <path d="M -38,-8 L 38,-8" stroke="#0284c7" stroke-width="7" />
        <circle cx="-24" cy="-20" r="7" fill="#dc2626" stroke="#ffffff" stroke-width="1.5" />
        <!-- Chest Telemetry Control Module -->
        <rect x="-24" y="4" width="48" height="32" rx="5" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5" />
        <line x1="-16" y1="14" x2="16" y2="14" stroke="#34d399" stroke-width="2.5" />
        <line x1="-16" y1="24" x2="8" y2="24" stroke="${pal.accent}" stroke-width="2.5" />
        <!-- Left Arm -->
        <path d="M -38,-16 Q -78,8 -88,36" fill="none" stroke="#f8fafc" stroke-width="18" stroke-linecap="round" />
        <circle cx="-90" cy="40" r="11" fill="#e2e8f0" stroke="#09090b" stroke-width="3" />
        ${armRight}
        <!-- Space Helmet & Semi-Translucent Gold/Cyan Visor Showing Expressive Eyes -->
        <circle cx="0" cy="-68" r="43" fill="#f8fafc" stroke="#09090b" stroke-width="4.5" />
        <ellipse cx="2" cy="-68" rx="32" ry="26" fill="#fed7aa" stroke="#09090b" stroke-width="3" />
        <path d="M -26,-78 Q 2,-96 30,-78 Q 16,-86 -12,-84 Z" fill="#3b1d0a" />
        <ellipse cx="-9" cy="-68" rx="4.5" ry="5.2" fill="#09090b" /><circle cx="-10.5" cy="-70" r="1.7" fill="#ffffff" />
        <ellipse cx="14" cy="-68" rx="4.5" ry="5.2" fill="#09090b" /><circle cx="12.5" cy="-70" r="1.7" fill="#ffffff" />
        <path d="M -5,-55 Q 3,-50 11,-55" fill="none" stroke="#7c2d12" stroke-width="2.2" stroke-linecap="round" />
        <!-- Translucent Visor Glaze & Starlight Reflection -->
        <ellipse cx="2" cy="-68" rx="32" ry="26" fill="url(#visor-${uid})" opacity="0.38" stroke="#09090b" stroke-width="3.5" />
        <path d="M -16,-83 Q 4,-92 22,-79" fill="none" stroke="#ffffff" stroke-width="4" stroke-linecap="round" opacity="0.9" />
      </g>
    `;
  }

  function renderScientistRig(uid, pal, scale) {
    const sc = scale || 1;
    return `
      <g transform="scale(${sc})">
        <!-- Cel-Shaded Lab Coat & NASA Flight Vest -->
        <path d="M -44,74 L -35,-24 Q 0,-38 35,-24 L 44,74 Z" fill="#f8fafc" stroke="#09090b" stroke-width="4" />
        <path d="M -24,-24 L -18,74 L 18,74 L 24,-24 Z" fill="#0f7f9f" stroke="#09090b" stroke-width="2.5" />
        <polygon points="-12,-24 0,24 12,-24" fill="#082f49" stroke="#09090b" stroke-width="2.5" />
        <circle cx="23" cy="4" r="6.5" fill="#0284c7" stroke="#fde047" stroke-width="1.8" />
        <!-- Raised Arm Holding Glowing GeneLab Tablet -->
        <path d="M 32,-12 Q 66,4 78,-18" fill="none" stroke="#f1f5f9" stroke-width="15" stroke-linecap="round" />
        <g transform="translate(88, -32) rotate(-10)">
          <rect x="-24" y="-32" width="48" height="60" rx="6" fill="#090d16" stroke="${pal.accent2}" stroke-width="3" />
          <path d="M -14,12 L -4,-4 L 6,4 L 16,-16" fill="none" stroke="#34d399" stroke-width="2.8" stroke-linecap="round" />
          <circle cx="16" cy="-16" r="3.5" fill="#fde047" />
        </g>
        <!-- Expressive Anime/Marvel Scientist Head, Layered Hair & AR Glasses -->
        <circle cx="0" cy="-58" r="31" fill="#fed7aa" stroke="#09090b" stroke-width="3.8" />
        <path d="M 14,-76 Q 28,-58 20,-34 Q 8,-28 0,-28 Q 18,-38 18,-62 Z" fill="#eab38f" opacity="0.7" />
        <path d="M -32,-60 Q -28,-98 6,-94 Q 36,-90 32,-56 Q 20,-76 -4,-74 Q -20,-74 -32,-60 Z" fill="#3b1d0a" stroke="#09090b" stroke-width="3.2" />
        <ellipse cx="-11" cy="-58" rx="4.5" ry="5.2" fill="#09090b" /><circle cx="-12.5" cy="-60" r="1.7" fill="#ffffff" />
        <ellipse cx="11" cy="-58" rx="4.5" ry="5.2" fill="#09090b" /><circle cx="9.5" cy="-60" r="1.7" fill="#ffffff" />
        <rect x="-22" y="-65" width="19" height="13" rx="3.5" fill="rgba(56,189,248,0.26)" stroke="#38bdf8" stroke-width="2.5" />
        <rect x="3" y="-65" width="19" height="13" rx="3.5" fill="rgba(56,189,248,0.26)" stroke="#38bdf8" stroke-width="2.5" />
        <line x1="-3" y1="-59" x2="3" y2="-59" stroke="#38bdf8" stroke-width="2.5" />
        <path d="M -8,-41 Q 1,-34 10,-41" fill="none" stroke="#7c2d12" stroke-width="2.6" stroke-linecap="round" />
      </g>
    `;
  }

  function renderGeneSentinelRig(symbol, uid, pal, scale) {
    const sc = scale || 1;
    const label = trunc(symbol || "SOG1", 10);
    return `
      <g transform="scale(${sc})">
        <circle r="94" fill="url(#glow-${uid})" />
        <polygon points="0,-80 70,-40 70,40 0,80 -70,40 -70,-40" fill="rgba(9,13,22,0.9)" stroke="${pal.accent}" stroke-width="4.2" />
        <polygon points="0,-62 54,-31 54,31 0,62 -54,31 -54,-31" fill="none" stroke="${pal.accent2}" stroke-width="2" stroke-dasharray="6 4" />
        <!-- Armored Visor Crest & Glowing Eyes -->
        <path d="M -34,-26 L 0,-46 L 34,-26 L 26,8 L -26,8 Z" fill="#1e1b4b" stroke="${pal.glow}" stroke-width="2.8" />
        <polygon points="-18,-14 -5,-10 -8,-4 -20,-8" fill="#38bdf8" />
        <polygon points="18,-14 5,-10 8,-4 20,-8" fill="#38bdf8" />
        <circle cx="0" cy="-28" r="5" fill="#fde047" />
        <rect x="-48" y="22" width="96" height="25" rx="5" fill="#09090b" stroke="${pal.glow}" stroke-width="2" />
        <text x="0" y="39" font-family="'JetBrains Mono', monospace" font-size="12.5" font-weight="900" fill="#ffffff" text-anchor="middle">${esc(label)}</text>
      </g>
    `;
  }

  function renderBotanicalHero(volume, uid, pal, scale) {
    const domain = (volume.study_domain || "").toLowerCase();
    const fam = (volume.plant_family || "").toLowerCase();
    const sc = scale || 1;

    if (domain.includes("epigenet") || domain.includes("methyl")) {
      return `
        <g transform="scale(${sc})">
          <circle r="195" fill="url(#glow-${uid})" />
          <path d="M -110,-220 C 90,-150 -90,-50 110,20 C -90,90 90,170 -90,230" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" />
          <path d="M 110,-220 C -90,-150 90,-50 -110,20 C 90,90 -90,170 90,230" fill="none" stroke="${pal.accent}" stroke-width="9" stroke-linecap="round" />
          ${[-180, -135, -90, -45, 0, 45, 90, 135, 180]
            .map(
              (y, idx) =>
                `<line x1="${idx % 2 === 0 ? -55 : -30}" y1="${y}" x2="${idx % 2 === 0 ? 55 : 30}" y2="${y}" stroke="${pal.accent2}" stroke-width="4" opacity="0.85" />` +
                `<circle cx="${idx % 2 === 0 ? -62 : 62}" cy="${y}" r="8" fill="${idx % 3 === 0 ? "#c084fc" : pal.accent}" stroke="#ffffff" stroke-width="2" />`
            )
            .join("")}
          <circle cx="0" cy="0" r="52" fill="#09090b" stroke="#ffffff" stroke-width="4" />
          <circle cx="0" cy="0" r="38" fill="url(#dots-light-${uid})" stroke="${pal.accent}" stroke-width="2" />
          <text x="0" y="6" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="900" fill="#ffffff" text-anchor="middle">5-mC</text>
        </g>
      `;
    }

    if (domain.includes("radiation")) {
      return `
        <g transform="scale(${sc})">
          <circle r="200" fill="url(#glow-${uid})" />
          <polygon points="0,-175 150,-88 150,88 0,175 -150,88 -150,-88" fill="rgba(9,9,11,0.75)" stroke="${pal.accent}" stroke-width="5" />
          <polygon points="0,-148 126,-74 126,74 0,148 -126,74 -126,-74" fill="url(#dots-light-${uid})" stroke="${pal.accent2}" stroke-width="2" stroke-dasharray="8 5" />
          <line x1="-260" y1="-160" x2="-92" y2="-56" stroke="#f43f5e" stroke-width="4" />
          <line x1="-250" y1="80" x2="-130" y2="30" stroke="#fb7185" stroke-width="3" />
          <circle cx="-92" cy="-56" r="14" fill="#ffffff" stroke="#f43f5e" stroke-width="4" />
          <path d="M 0,95 L 0,-70" stroke="#34d399" stroke-width="7" stroke-linecap="round" />
          <path d="M 0,-30 C -55,-85 -95,-45 -50,5 C -25,20 -8,5 0,-30 Z" fill="#10b981" stroke="#ffffff" stroke-width="3" />
          <path d="M 0,-45 C 55,-100 95,-60 50,-10 C 25,5 8,-10 0,-45 Z" fill="#34d399" stroke="#ffffff" stroke-width="3" />
          <text x="0" y="128" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="900" fill="#e9d5ff" text-anchor="middle">SOG1 CHECKPOINT</text>
        </g>
      `;
    }

    if (fam.includes("poaceae")) {
      return `
        <g transform="scale(${sc})">
          <circle r="190" fill="url(#glow-${uid})" />
          <path d="M 0,180 Q -20,20 -65,-170" fill="none" stroke="#ffffff" stroke-width="6" />
          <path d="M 0,180 Q 10,10 15,-195" fill="none" stroke="${pal.accent}" stroke-width="7" />
          <path d="M 0,180 Q 45,35 90,-145" fill="none" stroke="#ffffff" stroke-width="5" />
          ${[-165, -140, -115, -90, -65]
            .map(
              (y) =>
                `<ellipse cx="12" cy="${y}" rx="20" ry="9" transform="rotate(-28 12 ${y})" fill="#fde68a" stroke="#09090b" stroke-width="2.5" />` +
                `<ellipse cx="22" cy="${y + 10}" rx="20" ry="9" transform="rotate(28 22 ${y + 10})" fill="#fbbf24" stroke="#09090b" stroke-width="2.5" />`
            )
            .join("")}
          <path d="M 0,180 C -45,210 -85,180 -115,235 M 0,180 C 30,220 75,195 110,240 M 0,180 C -10,225 18,245 0,265" fill="none" stroke="${pal.accent2}" stroke-width="3.5" stroke-linecap="round" />
        </g>
      `;
    }

    if (fam.includes("solan")) {
      return `
        <g transform="scale(${sc})">
          <circle r="195" fill="url(#glow-${uid})" />
          <path d="M 0,165 C -18,75 -10,-45 0,-165" fill="none" stroke="#10b981" stroke-width="8" stroke-linecap="round" />
          <path d="M 0,40 C -75,15 -115,-25 -130,-70 M 0,-20 C 75,-45 110,-90 125,-135 M 0,-80 C -60,-120 -85,-165 -95,-195" fill="none" stroke="#34d399" stroke-width="5" stroke-linecap="round" />
          <circle cx="-88" cy="-35" r="24" fill="#ef4444" stroke="#ffffff" stroke-width="3.5" />
          <circle cx="-95" cy="-42" r="7" fill="#fda4af" opacity="0.85" />
          <circle cx="84" cy="-88" r="22" fill="#dc2626" stroke="#ffffff" stroke-width="3.5" />
          <circle cx="-55" cy="-145" r="17" fill="#fb7185" stroke="#ffffff" stroke-width="3" />
          <ellipse cx="0" cy="175" rx="95" ry="20" fill="#09090b" stroke="${pal.accent2}" stroke-width="3" />
        </g>
      `;
    }

    if (fam.includes("pterid") || domain.includes("spore") || domain.includes("fern")) {
      return `
        <g transform="scale(${sc})">
          <circle r="195" fill="url(#glow-${uid})" />
          <path d="M 0,170 C -10,45 -5,-55 35,-120 C 65,-165 10,-195 -20,-155 C -40,-130 -12,-95 10,-115" fill="none" stroke="#34d399" stroke-width="9" stroke-linecap="round" />
          ${[-60, -20, 20, 60, 100]
            .map((y, idx) => `<ellipse cx="${-38 + idx * 4}" cy="${y}" rx="34" ry="12" transform="rotate(${-15 + idx * 3} ${-38 + idx * 4} ${y})" fill="#10b981" stroke="#ffffff" stroke-width="2.5" />`)
            .join("")}
          <circle cx="0" cy="-140" r="14" fill="${pal.accent2}" stroke="#ffffff" stroke-width="3" />
        </g>
      `;
    }

    if (fam.includes("asteraceae")) {
      return `
        <g transform="scale(${sc})">
          <circle r="195" fill="url(#glow-${uid})" />
          <path d="M 0,70 C -140,30 -165,-110 -55,-145 C -20,-105 -10,-20 0,70 Z" fill="#059669" stroke="#ffffff" stroke-width="4" />
          <path d="M 0,70 C 140,30 165,-110 55,-145 C 20,-105 10,-20 0,70 Z" fill="#10b981" stroke="#ffffff" stroke-width="4" />
          <path d="M 0,70 C -85,-10 -80,-175 0,-195 C 80,-175 85,-10 0,70 Z" fill="#34d399" stroke="#09090b" stroke-width="4" />
          <rect x="-110" y="68" width="220" height="44" rx="10" fill="#09090b" stroke="${pal.accent2}" stroke-width="3" />
          <path d="M -50,112 C -65,165 -20,185 -40,220 M 0,112 C 15,170 -15,195 10,230 M 50,112 C 75,160 35,190 65,220" fill="none" stroke="#a7f3d0" stroke-width="3.5" />
        </g>
      `;
    }

    return `
      <g transform="scale(${sc})">
        <circle r="205" fill="url(#glow-${uid})" />
        <ellipse cx="0" cy="-78" rx="115" ry="26" fill="#09090b" stroke="#e2e8f0" stroke-width="4" />
        <path d="M 0,-80 C -95,-115 -140,-180 -65,-205 C -20,-195 -10,-125 0,-80 Z" fill="#10b981" stroke="#ffffff" stroke-width="3.5" />
        <path d="M 0,-80 C 95,-115 140,-180 65,-205 C 20,-195 10,-125 0,-80 Z" fill="#34d399" stroke="#ffffff" stroke-width="3.5" />
        <path d="M 0,-80 C -40,-165 0,-235 0,-235 C 0,-235 40,-165 0,-80 Z" fill="#6ee7b7" stroke="#09090b" stroke-width="3.5" />
        <path d="M -48,-76 C -76,10 -82,115 0,210 C 82,115 76,10 48,-76 Z" fill="#09090b" stroke="#ffffff" stroke-width="4" />
        <path d="M -34,-62 C -54,12 -58,100 0,182 C 58,100 54,12 34,-62 Z" fill="url(#glow-${uid})" stroke="${pal.accent}" stroke-width="2.5" />
        <path d="M -62,5 C -125,-10 -130,40 -165,25 M -68,55 C -125,65 -115,115 -155,110 M 62,10 C 125,-5 130,45 165,30 M 68,60 C 125,70 115,120 155,115" fill="none" stroke="#a7f3d0" stroke-width="3" stroke-linecap="round" />
        <circle cx="-18" cy="75" r="14" fill="#ffffff" stroke="#09090b" stroke-width="3" />
        <circle cx="20" cy="92" r="12" fill="#ffffff" stroke="#09090b" stroke-width="3" />
        <circle cx="-6" cy="122" r="11" fill="${pal.accent2}" stroke="#09090b" stroke-width="3" />
        <circle cx="14" cy="142" r="9" fill="#ffffff" stroke="#09090b" stroke-width="2.5" />
      </g>
    `;
  }

  /* ============================================================================
   * 14 BESPOKE SCENE ARCHETYPE RENDERERS (Arbitrary Panel Width x Height)
   * ============================================================================ */

  function renderScene(sceneKey, W, H, volume, page, uid, pal, seed, slotHint) {
    const minDim = Math.min(W, H);
    const sc = Math.max(0.42, Math.min(1.18, minDim / 480));
    // Shift focal center slightly left on full splash or bottom-right panels so right-side speech balloons have clean negative space
    const shiftLeft = slotHint === "splash" || slotHint === "right-bot" || slotHint === "right";
    const fx = shiftLeft ? W * 0.40 : W * 0.50;
    const fy = slotHint === "top-wide" ? H * 0.56 : H * 0.53;
    const cast0 = (volume.molecular_cast && volume.molecular_cast[0] && volume.molecular_cast[0].symbol) || "SOG1";
    const cast1 = (volume.molecular_cast && volume.molecular_cast[1] && volume.molecular_cast[1].symbol) || "HY5";
    const hwShort = trunc(volume.hardware_short || volume.hardware || "ISS Flight Chamber", 28);

    const SCENE_SFX = {
      rocket_launch: ["IGNITION!", "#fb923c", -11],
      jet_parabola: ["0.00g APEX!", "#fde047", -8],
      astronaut_kft: ["KFT FIX!", "#34d399", 7],
      centrifuge_rotor: ["SPIN 1.0g!", "#fbbf24", -7],
      atmosphere_chamber: ["kPa DROP!", "#38bdf8", 8],
      regolith_horizon: ["ROOT-GRIP!", "#4ade80", -6],
      dna_chromatin_repair: ["SOG1 SHIELD!", "#c084fc", -9],
      omics_sequencer: ["SEQ-LOCK!", "#2dd4bf", 6],
      root_statoliths: ["STATOLITH!", "#fde047", -7],
      cytoskeleton_wall: ["TUBULIN!", "#38bdf8", 6],
      photobiology_leds: ["660nm LED!", "#f472b6", -8],
      organelle_metabolism: ["ROS CLEAR!", "#4ade80", 7],
      crop_canopy_harvest: ["HARVEST!", "#34d399", -8],
      mission_control_lab: ["TELEMETRY!", "#38bdf8", -6],
    };

    let sceneMarkup = "";
    switch (sceneKey) {
      case "rocket_launch": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
          ${renderStarfield(W, H * 0.65, 38, seed)}
          ${renderClippedSpeedLines(W, H, fx, fy, 42, seed, "#f97316", minDim * 0.28)}
          <!-- Billowing Launch Smoke Clouds -->
          <circle cx="${fx - 95 * sc}" cy="${H * 0.88}" r="${75 * sc}" fill="#334155" stroke="#fde047" stroke-width="2" opacity="0.85" />
          <circle cx="${fx + 95 * sc}" cy="${H * 0.89}" r="${82 * sc}" fill="#1e293b" stroke="#fb923c" stroke-width="2" opacity="0.85" />
          <!-- Rocket / Orbiter Ascending -->
          <g transform="translate(${fx}, ${fy - 10 * sc}) rotate(-8) scale(${sc * 1.05})">
            <polygon points="-38,95 38,95 68,240 -68,240" fill="url(#plume-${uid})" />
            <!-- Side Boosters -->
            <rect x="-56" y="-25" width="22" height="120" rx="8" fill="#e2e8f0" stroke="#09090b" stroke-width="3.5" />
            <rect x="34" y="-25" width="22" height="120" rx="8" fill="#e2e8f0" stroke="#09090b" stroke-width="3.5" />
            <!-- Core Stage & Payload Fairing -->
            <path d="M -32,95 L -32,-85 Q 0,-165 32,-85 L 32,95 Z" fill="#ffffff" stroke="#09090b" stroke-width="4" />
            <rect x="-32" y="-30" width="64" height="22" fill="#09090b" />
            <!-- Glowing Payload Window Showing Live Seedlings -->
            <circle cx="0" cy="-68" r="20" fill="#064e3b" stroke="#34d399" stroke-width="3" />
            <path d="M 0,-54 L 0,-76 M 0,-66 C -10,-76 -6,-84 0,-70 M 0,-66 C 10,-76 6,-84 0,-70" fill="none" stroke="#6ee7b7" stroke-width="3" stroke-linecap="round" />
          </g>
          ${renderKirbyKrackle(fx, H * 0.82, 110 * sc, 14, seed, "#fb923c")}
        `;
      }

      case "jet_parabola": {
        sceneMarkup = `
          ${renderWorldBackdrop("Suborbital", W, H, uid, pal, seed)}
          ${renderClippedSpeedLines(W, H, fx, fy, 36, seed + 5, "#38bdf8", minDim * 0.25)}
          <!-- Parabolic Zero-G Trajectory Arc -->
          <path d="M ${W * 0.05},${H * 0.84} Q ${fx},${H * 0.06} ${W * 0.95},${H * 0.84}" fill="none" stroke="#fbbf24" stroke-width="4" stroke-dasharray="12 7" />
          <!-- Supersonic F-104 / C-9 Research Aircraft -->
          <g transform="translate(${fx - 30 * sc}, ${fy - 25 * sc}) rotate(-18) scale(${sc * 1.05})">
            <polygon points="-130,12 115,0 -95,-22" fill="#f8fafc" stroke="#09090b" stroke-width="4" />
            <polygon points="-55,6 -15,52 22,4" fill="#ef4444" stroke="#09090b" stroke-width="3.5" />
            <polygon points="-115,-8 -138,-48 -84,-14" fill="#0284c7" stroke="#09090b" stroke-width="3.5" />
            <ellipse cx="42" cy="-8" rx="28" ry="11" fill="url(#visor-${uid})" stroke="#09090b" stroke-width="3" />
            <polygon points="-130,6 -195,18 -195,-8" fill="url(#plume-${uid})" />
          </g>
          <!-- Inset Floating Seedling Cassette in 20s Freefall -->
          <g transform="translate(${fx + 125 * sc}, ${fy + 55 * sc}) scale(${sc * 0.72})">
            <circle r="76" fill="rgba(9,13,22,0.9)" stroke="#34d399" stroke-width="3.5" />
            <path d="M 0,38 L 0,-28 M 0,-4 C -26,-26 -18,-44 0,-16 M 0,-4 C 26,-26 18,-44 0,-16" fill="none" stroke="#34d399" stroke-width="5" stroke-linecap="round" />
            <text x="0" y="58" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="900" fill="#fde047" text-anchor="middle">0.00g APEX</text>
          </g>
        `;
      }

      case "astronaut_kft": {
        sceneMarkup = `
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed)}
          <rect width="${W}" height="${H}" fill="url(#dots-light-${uid})" opacity="0.28" />
          <!-- Astronaut Executing On-Orbit KFT RNAlater Fixation -->
          <g transform="translate(${fx - 75 * sc}, ${fy + 32 * sc})">
            ${renderAstronautRig(uid, pal, sc * 1.12, "fixation")}
          </g>
          <!-- Floating Kennedy Space Center Fixation Tube (KFT) -->
          <g transform="translate(${fx + 95 * sc}, ${fy - 10 * sc}) rotate(14) scale(${sc * 1.05})">
            <circle r="88" fill="url(#glow-${uid})" />
            <rect x="-32" y="-92" width="64" height="184" rx="18" fill="rgba(15,23,42,0.92)" stroke="#e2e8f0" stroke-width="4" />
            <rect x="-24" y="-45" width="48" height="118" rx="10" fill="rgba(16,185,129,0.28)" stroke="#34d399" stroke-width="2" />
            <!-- Plunger Actuation -->
            <rect x="-20" y="-122" width="40" height="30" rx="5" fill="#ef4444" stroke="#09090b" stroke-width="3.5" />
            <!-- Suspended Plant Inside RNAlater -->
            <path d="M 0,52 L 0,-20 M 0,8 C -20,-12 -14,-28 0,-8 M 0,8 C 20,-12 14,-28 0,-8" fill="none" stroke="#6ee7b7" stroke-width="4.5" stroke-linecap="round" />
            <circle cx="-12" cy="28" r="4" fill="#7dd3fc" />
            <circle cx="14" cy="-18" r="3.5" fill="#7dd3fc" />
          </g>
        `;
      }

      case "centrifuge_rotor": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
          <rect width="${W}" height="${H}" fill="url(#grid-hud-${uid})" />
          ${renderClippedSpeedLines(W, H, fx, fy, 32, seed + 21, pal.accent2, minDim * 0.34)}
          <!-- EMCS / Fractional-G Dual Centrifuge Rotor -->
          <g transform="translate(${fx}, ${fy}) scale(${sc * 1.08})">
            <circle r="152" fill="rgba(9,13,22,0.92)" stroke="#e2e8f0" stroke-width="5" />
            <circle r="132" fill="none" stroke="${pal.accent}" stroke-width="3" stroke-dasharray="14 8" />
            <circle r="92" fill="none" stroke="${pal.accent2}" stroke-width="2" stroke-dasharray="6 6" />
            <!-- 4 Swinging Seedling Cuvette Gondolas -->
            ${[0, 90, 180, 270]
              .map(
                (deg, idx) => `
                <g transform="rotate(${deg + 25})">
                  <line x1="0" y1="0" x2="108" y2="0" stroke="#94a3b8" stroke-width="6" />
                  <rect x="82" y="-22" width="46" height="44" rx="6" fill="#064e3b" stroke="#34d399" stroke-width="3" />
                  <path d="M 96,0 L 118,0 M 108,0 L 102,-10 M 108,0 L 102,10" fill="none" stroke="#6ee7b7" stroke-width="3" stroke-linecap="round" />
                  <text x="105" y="34" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="900" fill="#fde047" text-anchor="middle">${["0.0g", "0.16g", "0.38g", "1.0g"][idx]}</text>
                </g>
              `
              )
              .join("")}
            <circle r="28" fill="#09090b" stroke="${pal.glow}" stroke-width="4" />
            <text x="0" y="5" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="900" fill="#ffffff" text-anchor="middle">ROTOR</text>
          </g>
        `;
      }

      case "atmosphere_chamber": {
        sceneMarkup = `
          ${renderWorldBackdrop(volume.world || "Ground Analog", W, H, uid, pal, seed)}
          <!-- Low-Pressure Hypobaric / Submergence Bell Dome -->
          <g transform="translate(${fx}, ${fy + 16 * sc}) scale(${sc * 1.06})">
            <circle r="155" fill="url(#glow-${uid})" />
            <path d="M -125,90 L -125,-25 A 125 125 0 0 1 125,-25 L 125,90 Z" fill="rgba(8,20,38,0.86)" stroke="#38bdf8" stroke-width="5" />
            <path d="M -105,80 L -105,-20 A 105 105 0 0 1 105,-20 L 105,80" fill="none" stroke="#7dd3fc" stroke-width="2" stroke-dasharray="8 6" />
            <!-- Pressure Gauge Dial -->
            <g transform="translate(-125, -75)">
              <circle r="32" fill="#09090b" stroke="#fbbf24" stroke-width="3.5" />
              <line x1="0" y1="4" x2="-16" y2="-14" stroke="#ef4444" stroke-width="3.5" stroke-linecap="round" />
              <text x="0" y="20" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="900" fill="#fde047" text-anchor="middle">kPa / O₂</text>
            </g>
            <!-- Swirling Vapor / Hypoxia Currents & Resilient Canopy -->
            <path d="M -85,-10 Q 0,-45 85,-10" fill="none" stroke="#38bdf8" stroke-width="3" opacity="0.7" />
            <path d="M -75,25 Q 0,-10 75,25" fill="none" stroke="#34d399" stroke-width="3" opacity="0.7" />
            <g transform="translate(0, 28) scale(0.45)">
              ${renderBotanicalHero(volume, uid, pal, 1)}
            </g>
            <rect x="-142" y="88" width="284" height="24" rx="6" fill="#1e293b" stroke="#09090b" stroke-width="3.5" />
          </g>
        `;
      }

      case "regolith_horizon": {
        const regWorld = volume.world === "Mars" ? "Mars" : "Moon";
        sceneMarkup = `
          ${renderWorldBackdrop(regWorld, W, H, uid, pal, seed)}
          <!-- Jagged Regolith Simulant / Apollo Basalt Cutaway with Glowing Roots -->
          <g transform="translate(${fx}, ${fy + 22 * sc}) scale(${sc * 1.05})">
            <circle r="150" fill="url(#glow-${uid})" />
            <!-- Transparent Habitat Cylinder on Regolith -->
            <rect x="-105" y="-120" width="210" height="215" rx="16" fill="rgba(9,13,22,0.82)" stroke="#f8fafc" stroke-width="4" />
            <path d="M -102,12 L -55,2 L 8,16 L 62,4 L 102,14 L 102,92 L -102,92 Z" fill="${regWorld === "Mars" ? "#7c2d12" : "#27272a"}" stroke="${pal.accent}" stroke-width="3" />
            <!-- Sharp Mineral Grains -->
            <polygon points="-68,42 -52,32 -44,50" fill="#a1a1aa" />
            <polygon points="34,48 54,36 62,56" fill="#d4d4d8" />
            <polygon points="-12,64 8,54 16,74" fill="#71717a" />
            <!-- Emerald Shoot & Bioluminescent Stress Roots Piercing Regolith -->
            <path d="M 0,10 L 0,-68" stroke="#34d399" stroke-width="7" stroke-linecap="round" />
            <path d="M 0,-32 C -52,-75 -82,-35 -42,0 C -18,12 -5,0 0,-32 Z" fill="#10b981" stroke="#ffffff" stroke-width="3" />
            <path d="M 0,-42 C 52,-85 82,-45 42,-10 C 18,2 5,-10 0,-42 Z" fill="#34d399" stroke="#ffffff" stroke-width="3" />
            <path d="M 0,10 C -22,42 -56,52 -74,82 M 0,10 C 18,45 48,58 68,84 M 0,10 L -4,86" fill="none" stroke="#fde047" stroke-width="4" stroke-linecap="round" />
          </g>
        `;
      }

      case "dna_chromatin_repair": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="url(#sky-${uid})" />
          ${renderStarfield(W, H, 36, seed + 9)}
          ${renderKirbyKrackle(fx, fy, 165 * sc, 18, seed, pal.accent)}
          <!-- Cosmic HZE / Gamma Ray Bolt & DNA Helix + Gene Sentinel -->
          <line x1="0" y1="${H * 0.12}" x2="${fx - 25 * sc}" y2="${fy}" stroke="#f43f5e" stroke-width="${5 * sc}" />
          <g transform="translate(${fx - 45 * sc}, ${fy}) scale(${sc * 0.72})">
            ${renderBotanicalHero({ study_domain: "Epigenetics & Methylome" }, uid, pal, 1)}
          </g>
          <g transform="translate(${fx + 95 * sc}, ${fy + 8 * sc})">
            ${renderGeneSentinelRig(cast0, uid, pal, sc * 0.92)}
          </g>
        `;
      }

      case "omics_sequencer": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="#070c17" />
          <rect width="${W}" height="${H}" fill="url(#grid-hud-${uid})" />
          <!-- Space Biologist Inspecting Holographic Volcano Plot & RNA-Seq Heatmap -->
          <g transform="translate(${fx - 105 * sc}, ${fy + 42 * sc})">
            ${renderScientistRig(uid, pal, sc * 1.08)}
          </g>
          <g transform="translate(${fx + 65 * sc}, ${fy - 8 * sc}) scale(${sc * 0.96})">
            <rect x="-125" y="-105" width="250" height="205" rx="10" fill="rgba(15,23,42,0.94)" stroke="${pal.accent2}" stroke-width="3.5" />
            <text x="-108" y="-80" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="900" fill="${pal.glow}">OSDR MULTI-OMICS · ${esc(volume.accession)}</text>
            <!-- Volcano Plot Axes & DEGs -->
            <line x1="-95" y1="68" x2="105" y2="68" stroke="#64748b" stroke-width="2" />
            <line x1="5" y1="68" x2="5" y2="-62" stroke="#64748b" stroke-width="2" stroke-dasharray="4 4" />
            <!-- Downregulated Left Cloud -->
            <circle cx="-62" cy="-28" r="7" fill="#fb7185" /><circle cx="-48" cy="-8" r="6" fill="#fb7185" /><circle cx="-78" cy="-42" r="8" fill="#f43f5e" />
            <!-- Upregulated Right Cloud -->
            <circle cx="58" cy="-35" r="8" fill="#34d399" /><circle cx="76" cy="-52" r="9" fill="#10b981" /><circle cx="44" cy="-14" r="6" fill="#34d399" />
            <text x="74" y="-66" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="900" fill="#6ee7b7" text-anchor="middle">${esc(trunc(cast0, 9))}</text>
            <text x="-72" y="-56" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="900" fill="#fda4af" text-anchor="middle">${esc(trunc(cast1, 9))}</text>
          </g>
        `;
      }

      case "root_statoliths": {
        sceneMarkup = `
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed)}
          <rect width="${W}" height="${H}" fill="url(#dots-light-${uid})" opacity="0.22" />
          <g transform="translate(${fx}, ${fy + 6 * sc})">
            ${renderBotanicalHero({ study_domain: "Microgravity", plant_family: "Brassicaceae" }, uid, pal, sc * 0.72)}
          </g>
          <!-- Magnified Columella Statocyte Callout Ring -->
          <g transform="translate(${fx + 128 * sc}, ${fy - 36 * sc}) scale(${sc * 0.78})">
            <circle r="72" fill="#090d16" stroke="#38bdf8" stroke-width="4" />
            <rect x="-42" y="-42" width="84" height="84" rx="10" fill="none" stroke="#34d399" stroke-width="2.5" />
            <circle cx="-16" cy="-12" r="11" fill="#fde047" stroke="#09090b" stroke-width="2.5" />
            <circle cx="18" cy="6" r="12" fill="#fde047" stroke="#09090b" stroke-width="2.5" />
            <circle cx="-8" cy="22" r="10" fill="#38bdf8" stroke="#09090b" stroke-width="2.5" />
            <text x="0" y="60" font-family="'JetBrains Mono', monospace" font-size="10.5" font-weight="900" fill="#ffffff" text-anchor="middle">0g STATOLITHS</text>
          </g>
        `;
      }

      case "cytoskeleton_wall": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="#051314" />
          <rect width="${W}" height="${H}" fill="url(#grid-hud-${uid})" />
          <!-- Bioluminescent Cellulose / Xylan / Cortical Microtubule Lattice -->
          <g transform="translate(${fx}, ${fy}) scale(${sc * 1.05})">
            <circle r="158" fill="url(#glow-${uid})" />
            <rect x="-135" y="-110" width="270" height="220" rx="22" fill="rgba(6,78,59,0.55)" stroke="#34d399" stroke-width="5" />
            <!-- Diagonal Helical Microtubule Arrays -->
            ${[-90, -45, 0, 45, 90]
              .map(
                (off) =>
                  `<line x1="-125" y1="${off - 35}" x2="125" y2="${off + 35}" stroke="#38bdf8" stroke-width="4.5" opacity="0.88" />` +
                  `<line x1="-125" y1="${off + 35}" x2="125" y2="${off - 35}" stroke="#fde047" stroke-width="2.8" stroke-dasharray="8 6" opacity="0.82" />`
              )
              .join("")}
            <circle cx="-48" cy="-18" r="14" fill="#ec4899" stroke="#ffffff" stroke-width="3" />
            <circle cx="52" cy="22" r="14" fill="#34d399" stroke="#ffffff" stroke-width="3" />
            <rect x="-92" y="72" width="184" height="28" rx="6" fill="#09090b" stroke="#34d399" stroke-width="2" />
            <text x="0" y="90" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="900" fill="#a7f3d0" text-anchor="middle">CELL WALL &amp; TUBULIN</text>
          </g>
        `;
      }

      case "photobiology_leds": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="#0d061a" />
          <!-- Red (660nm) & Blue (450nm) Narrowband LED Array -->
          <g transform="translate(${fx}, ${fy}) scale(${sc * 1.05})">
            <polygon points="-135,-125 135,-125 185,135 -185,135" fill="rgba(236,72,153,0.18)" />
            <polygon points="-85,-125 85,-125 125,135 -125,135" fill="rgba(56,189,248,0.2)" />
            <rect x="-148" y="-135" width="296" height="28" rx="6" fill="#09090b" stroke="#f8fafc" stroke-width="3.5" />
            ${[-115, -70, -25, 20, 65, 110]
              .map(
                (lx, i) =>
                  `<circle cx="${lx}" cy="-121" r="8" fill="${i % 2 === 0 ? "#f43f5e" : "#38bdf8"}" stroke="#ffffff" stroke-width="2" />` +
                  `<line x1="${lx}" y1="-108" x2="${lx * 1.15}" y2="95" stroke="${i % 2 === 0 ? "#f43f5e" : "#38bdf8"}" stroke-width="2.5" stroke-dasharray="7 5" opacity="0.72" />`
              )
              .join("")}
            <g transform="translate(0, 35) scale(0.55)">
              ${renderBotanicalHero(volume, uid, pal, 1)}
            </g>
          </g>
        `;
      }

      case "organelle_metabolism": {
        sceneMarkup = `
          <rect width="${W}" height="${H}" fill="#041210" />
          ${renderKirbyKrackle(fx, fy, 155 * sc, 16, seed + 44, "#34d399")}
          <!-- Chloroplast Thylakoid Stacks + ROS / Polyamine Scavenger Shield -->
          <g transform="translate(${fx}, ${fy}) scale(${sc * 1.04})">
            <ellipse cx="0" cy="0" rx="152" ry="102" fill="#064e3b" stroke="#34d399" stroke-width="5" />
            <ellipse cx="0" cy="0" rx="134" ry="84" fill="#022c22" stroke="#6ee7b7" stroke-width="2" stroke-dasharray="8 5" />
            <!-- Grana Stacks -->
            ${[-72, 0, 72]
              .map(
                (gx) => `
                <g transform="translate(${gx}, 0)">
                  <rect x="-24" y="-42" width="48" height="16" rx="6" fill="#10b981" stroke="#ffffff" stroke-width="2" />
                  <rect x="-24" y="-20" width="48" height="16" rx="6" fill="#34d399" stroke="#ffffff" stroke-width="2" />
                  <rect x="-24" y="2" width="48" height="16" rx="6" fill="#10b981" stroke="#ffffff" stroke-width="2" />
                  <rect x="-24" y="24" width="48" height="16" rx="6" fill="#059669" stroke="#ffffff" stroke-width="2" />
                </g>
              `
              )
              .join("")}
            <line x1="-48" y1="-12" x2="-24" y2="-12" stroke="#fde047" stroke-width="4" />
            <line x1="24" y1="10" x2="48" y2="10" stroke="#fde047" stroke-width="4" />
          </g>
        `;
      }

      case "crop_canopy_harvest": {
        sceneMarkup = `
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed + 17)}
          <!-- Astronaut & Lush Orbital Veggie / APH Crop Harvest -->
          <g transform="translate(${fx - 102 * sc}, ${fy + 38 * sc})">
            ${renderAstronautRig(uid, pal, sc * 0.98, "harvest")}
          </g>
          <g transform="translate(${fx + 62 * sc}, ${fy + 16 * sc})">
            ${renderBotanicalHero(volume, uid, pal, sc * 0.68)}
          </g>
        `;
      }

      case "mission_control_lab":
      default: {
        sceneMarkup = `
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed + 63)}
          <rect width="${W}" height="${H}" fill="url(#grid-hud-${uid})" />
          <!-- Principal Investigator + Flight Hardware Telemetry Compare -->
          <g transform="translate(${fx - 95 * sc}, ${fy + 42 * sc})">
            ${renderScientistRig(uid, pal, sc * 1.04)}
          </g>
          <g transform="translate(${fx + 78 * sc}, ${fy + 6 * sc}) scale(${sc * 0.92})">
            <rect x="-112" y="-92" width="224" height="178" rx="12" fill="rgba(9,13,22,0.9)" stroke="${pal.accent}" stroke-width="3.5" />
            <rect x="-98" y="-78" width="196" height="22" rx="4" fill="${pal.accent}" opacity="0.88" />
            <text x="0" y="-62" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="900" fill="#09090b" text-anchor="middle">${esc(hwShort.toUpperCase())}</text>
            <g transform="translate(0, 30) scale(0.35)">
              ${renderBotanicalHero(volume, uid, pal, 1)}
            </g>
          </g>
        `;
        break;
      }
    }

    const sfxCfg = SCENE_SFX[sceneKey] || SCENE_SFX.mission_control_lab;
    const sfxX = slotHint === "splash" ? W * 0.20 : Math.min(W - 95, Math.max(95, fx + (shiftLeft ? 135 * sc : -125 * sc)));
    const sfxY = Math.max(58, Math.min(H - 58, H * 0.24));

    return `
      ${sceneMarkup}
      <!-- Track 1 Seinen Comic Finishing Pass: Cel Shadow, Rim Light, Halftone Vignette & SFX -->
      <rect width="${W}" height="${H}" fill="url(#dense-${uid})" opacity="0.22" pointer-events="none" />
      <rect width="${W}" height="${H}" fill="url(#cel-shade-${uid})" pointer-events="none" />
      <rect width="${W}" height="${H}" fill="url(#rim-light-${uid})" pointer-events="none" />
      ${slotHint !== "left" ? renderComicSFX(sfxX, sfxY, sfxCfg[0], sfxCfg[1], sfxCfg[2]) : ""}
    `;
  }

  /**
   * Renders Quantitative OSDR Telemetry & Pathway Panel (used in Infographic Spreads)
   */
  function renderScientificTelemetryPanel(volume, uid, pal, pw, ph) {
    const metrics = (volume.key_metrics || []).slice(0, 4);
    const domain = volume.study_domain || "Microgravity & Gravitropism";
    const domainLow = domain.toLowerCase();

    const barRows = metrics.length
      ? metrics
          .map((m, idx) => {
            const y = 165 + idx * 78;
            const barMaxW = pw - 90;
            const barW = Math.max(48, Math.round((barMaxW * (m.score || 68)) / 100));
            const barColor = m.trend === "up" ? "#10b981" : m.trend === "down" ? "#f43f5e" : pal.accent2;
            const arrow = m.trend === "up" ? "▲" : m.trend === "down" ? "▼" : "◆";
            return `
              <g transform="translate(26, ${y})">
                <text x="0" y="15" font-family="'JetBrains Mono', monospace" font-size="12.5" font-weight="800" fill="#f8fafc">${esc(trunc(m.label, 34))}</text>
                <text x="${pw - 52}" y="15" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="800" fill="${barColor}" text-anchor="end">${arrow} ${esc(trunc(m.value, 26))}</text>
                <rect x="0" y="24" width="${pw - 52}" height="16" rx="4" fill="#1e293b" />
                <rect x="0" y="24" width="${Math.min(pw - 52, barW)}" height="16" rx="4" fill="${barColor}" />
                <text x="0" y="56" font-family="'Inter', sans-serif" font-size="11" fill="#94a3b8">${esc(trunc(m.detail || "", 62))}</text>
              </g>
            `;
          })
          .join("")
      : `<text x="28" y="220" font-family="'JetBrains Mono', monospace" font-size="14" fill="#cbd5e1">Multi-omics spaceflight dataset verified via NASA OSDR ${esc(volume.accession)}</text>`;

    let schematicLabel = "1g GROUND CONTROL  ──▶  0g SPACEFLIGHT TRANSCRIPTOME SHIFT";
    if (domainLow.includes("radiation")) schematicLabel = "IONIZING HZE / GAMMA  ──▶  ATM / SOG1 CHECKPOINT  ──▶  DSB REPAIR";
    else if (domainLow.includes("epigenet")) schematicLabel = "SPACEFLIGHT STRESS  ──▶  CG / CHG / CHH 5mC  ──▶  CHROMATIN MEMORY";
    else if (domainLow.includes("regolith")) schematicLabel = "IONIC REGOLITH SUBSTRATE  ──▶  ROS ANTIOXIDANTS  ──▶  ROOT ADAPTATION";

    return `
      <rect width="${pw}" height="${ph}" fill="#090d16" />
      <rect width="${pw}" height="${ph}" fill="url(#grid-hud-${uid})" />
      <!-- Bottom-anchored header below top-left HTML caption zone -->
      <rect x="22" y="112" width="${pw - 44}" height="38" rx="6" fill="#111827" stroke="${pal.accent}" stroke-width="2" />
      <text x="38" y="136" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="900" fill="${pal.glow}">📊 QUANTITATIVE OSDR LEDGER · ${esc(volume.accession)}${volume.sample_count ? ` (n=${volume.sample_count})` : ""}</text>
      ${barRows}
      <rect x="22" y="${ph - 84}" width="${pw - 44}" height="58" rx="8" fill="#0f172a" stroke="${pal.accent2}" stroke-width="2" />
      <text x="${pw / 2}" y="${ph - 50}" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="800" fill="#e0f2fe" text-anchor="middle">${esc(schematicLabel)}</text>
    `;
  }

  /* ============================================================================
   * SEINEN MANGA TANKOBON COVER (900x1200) — v4 Character-Driven Edition
   * ============================================================================ */

  function renderMangaCover(volume) {
    const W = 900;
    const H = 1200;
    const seed = hashStr(volume.accession + "_" + volume.volume);
    const uid = "cov_" + volume.volume;
    const pal = getPalette(volume);
    const volNumStr = String(volume.volume).padStart(2, "0");
    const castChips = (volume.molecular_cast || []).slice(0, 3);
    const useAstronaut = volume.world !== "Ground Analog" && volume.volume % 3 !== 0;
    const leadSym = (castChips[0] && castChips[0].symbol) || volume.accession;

    return `
      <svg class="manga-svg-cover" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="AstroBotanical GeneLab Graphical Catalogue Volume ${volNumStr} Manga Cover">
        ${buildDefs(uid, pal)}
        <clipPath id="clip-cov-${uid}">
          <rect x="0" y="0" width="${W}" height="${H}" />
        </clipPath>

        <g clip-path="url(#clip-cov-${uid})">
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed)}
          <rect width="${W}" height="${H}" fill="url(#dots-light-${uid})" opacity="0.48" />
          <rect width="${W}" height="${H}" fill="url(#hatch-${uid})" opacity="0.75" />
          <!-- Luminous Atmospheric Rim-Light Halo behind Botanical Hero -->
          <circle cx="${W * 0.56}" cy="${H * 0.50}" r="360" fill="url(#glow-${uid})" opacity="0.88" />
          <circle cx="${W * 0.56}" cy="${H * 0.50}" r="245" fill="none" stroke="${pal.glow}" stroke-width="1.6" stroke-dasharray="10 8" opacity="0.34" />
          <text x="54" y="320" font-family="'Hiragino Kaku Gothic Pro', 'Noto Sans JP', sans-serif" font-size="42" font-weight="900" fill="#ffffff" opacity="0.15" writing-mode="tb" letter-spacing="10">アストロボタニカ</text>
          <g opacity="0.38">
            ${renderClippedSpeedLines(W, H, W * 0.54, H * 0.50, 48, seed, pal.accent2, 165)}
          </g>
          ${renderKirbyKrackle(W * 0.54, H * 0.50, 260, 20, seed, pal.accent)}

          <!-- Central Botanical / Molecular Hero -->
          <g transform="translate(${W * 0.56}, ${H * 0.50})">
            ${renderBotanicalHero(volume, uid, pal, 1.16)}
          </g>

          <!-- Foreground Character Lead (Astronaut or Space Biologist PI) -->
          <g transform="translate(215, 920)">
            ${useAstronaut ? renderAstronautRig(uid, pal, 1.68, "fixation") : renderScientistRig(uid, pal, 1.72)}
          </g>

          <!-- Floating Gene Sentinel Emblem Bottom-Right -->
          <g transform="translate(715, 915)">
            ${renderGeneSentinelRig(leadSym, uid, pal, 1.08)}
          </g>

          <!-- Cinematic Vignette & Bottom Title Legibility Scrim -->
          <rect width="${W}" height="${H}" fill="url(#vignette-${uid})" />
          <rect x="0" y="${H - 320}" width="${W}" height="320" fill="url(#scrim-bot-${uid})" />

          <!-- Right-Side Scientific Telemetry Reticle -->
          <g transform="translate(${W - 224}, 256)">
            <rect x="0" y="0" width="190" height="32" rx="4" fill="rgba(6,9,15,0.9)" stroke="${pal.accent}" stroke-width="1.9" />
            <text x="95" y="21" font-family="'JetBrains Mono', monospace" font-size="12.5" font-weight="800" fill="${pal.glow}" text-anchor="middle">${esc(pal.tag)}</text>
            ${castChips
              .map(
                (c, i) => `
                <g transform="translate(18, ${44 + i * 32})">
                  <rect x="0" y="0" width="172" height="24" rx="4" fill="rgba(6,9,15,0.86)" stroke="rgba(255,255,255,0.28)" stroke-width="1.2" />
                  <circle cx="13" cy="12" r="4" fill="${c.direction === "up" ? "#34d399" : c.direction === "down" ? "#fb7185" : pal.accent2}" />
                  <text x="26" y="16" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="800" fill="#f8fafc">${esc(trunc(c.symbol, 16))}</text>
                </g>
              `
              )
              .join("")}
          </g>
          <!-- Double-Ruled Seinen Tankobon Border & Corner Registration Brackets -->
          <rect x="14" y="14" width="${W - 28}" height="${H - 28}" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.30" />
          <rect x="22" y="22" width="${W - 44}" height="${H - 44}" fill="none" stroke="${pal.accent}" stroke-width="1" opacity="0.45" />
          <g stroke="${pal.glow}" stroke-width="3" fill="none" opacity="0.72">
            <path d="M 14 54 L 14 14 L 54 14" />
            <path d="M ${W - 54} 14 L ${W - 14} 14 L ${W - 14} 54" />
            <path d="M 14 ${H - 54} L 14 ${H - 14} L 54 ${H - 14}" />
            <path d="M ${W - 54} ${H - 14} L ${W - 14} ${H - 14} L ${W - 14} ${H - 54}" />
          </g>
        </g>
      </svg>
    `;
  }

  /* ============================================================================
   * 12-ARCHETYPE MOLECULAR & DRAMATIS CAST PORTRAIT CARDS (220x220 Square WebP)
   * ============================================================================ */

  function resolveCastPortraitAsset(actor, volume) {
    const arch = (actor && actor.archetype) || "omics_sentinel";
    const sym = String((actor && (actor.symbol || actor.name)) || "");
    const role = String((actor && actor.role) || "");
    const desc = String((actor && actor.description) || "");
    const text = (sym + " " + role).toLowerCase();
    const full = (sym + " " + role + " " + desc).toLowerCase();

    // 1. Specific scientific gene/actor semantic overrides for crisp portrait diversity
    if (/biologist|geologist|researcher|investigator|professor|\(uf\)|dr\.|author/i.test(sym + " " + role + " " + desc.slice(0, 80))) {
      return "assets/astro_botanica/cast_archetypes/crew_botanist.webp";
    }
    if (/astronaut|commander|payload specialist|flight engineer|crew\b/i.test(text)) {
      return "assets/astro_botanica/cast_archetypes/crew_astronaut.webp";
    }
    if (/^(hy5|phy[a-e]|cry[12]|phot[12]|uvr8|pif\d)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/photoreceptor.webp";
    }
    if (/^(dreb|hsf|hsp|cor\d|rd29|cold|heat)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/chaperone_shield.webp";
    }
    if (/^(tch\d|xth|exp[a-z]|cesa|csla|prx|per\d|cell wall)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/cellwall_architect.webp";
    }
    if (/^(jaz|coi1|myc2|ein|etr|abf|abi|npr|gid|della|arf|iaa)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/hormone_herald.webp";
    }
    if (/^(pgp|pin\d|abcb|aux1|lax|arg1|statolith)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/auxin_navigator.webp";
    }
    if (/^(sog1|atm|atr|rad\d|brca|ku\d|xrcc|lig4|parp)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/guardian_repair.webp";
    }
    if (/^(rbohd|zat\d|sod|cat|apx|gpx|gst|ros)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/ros_alchemist.webp";
    }
    if (/^(pdc|adh|tip\d|pip\d|hre|erfvii|aox)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/hypoxia_channel.webp";
    }
    if (/^(met1|cmt\d|drm\d|ros1|dme|5mc|5-mc|hdac|kyp)/i.test(sym.trim())) {
      return "assets/astro_botanica/cast_archetypes/epigenome_weaver.webp";
    }
    if (/apollo\s*1[12]|mare dust|mature/i.test(text)) {
      return "assets/astro_botanica/cast_archetypes/ros_alchemist.webp";
    }
    if (/apollo\s*17|immature|jsc-1a|simulant|regolith/i.test(text)) {
      return "assets/astro_botanica/cast_archetypes/cellwall_architect.webp";
    }

    // 2. Archetype-level mapping
    if (arch === "scientist_crew") {
      return /astronaut|crew|commander|specialist|flight|pilot/i.test(full)
        ? "assets/astro_botanica/cast_archetypes/crew_astronaut.webp"
        : "assets/astro_botanica/cast_archetypes/crew_botanist.webp";
    }
    if (arch === "crop_cultivar") {
      const fam = String((volume && volume.plant_family) || "").toLowerCase();
      const org = String((volume && volume.organism) || "").toLowerCase();
      const domain = String((volume && volume.study_domain) || "").toLowerCase();
      if (fam.includes("asteraceae") || /lactuca|lettuce|romaine|zinnia/i.test(org + " " + text)) {
        return "assets/astro_botanica/cast_archetypes/crop_lettuce.webp";
      }
      if (fam.includes("poaceae") || /brachypodium|triticum|wheat|oryza|rice|barley|zea|grass/i.test(org + " " + text)) {
        return "assets/astro_botanica/cast_archetypes/crop_cereal.webp";
      }
      if (fam.includes("solan") || /solanum|tomato|pepper|capsicum|potato/i.test(org + " " + text)) {
        return "assets/astro_botanica/cast_archetypes/crop_solanum.webp";
      }
      if (fam.includes("pterid") || domain.includes("spore") || domain.includes("fern") || /ceratopteris|fern|moss|physcomitrium/i.test(org + " " + text)) {
        return "assets/astro_botanica/cast_archetypes/crop_fern.webp";
      }
      return "assets/astro_botanica/cast_archetypes/crop_arabidopsis.webp";
    }
    const MAP = {
      photoreceptor: "photoreceptor",
      guardian_repair: "guardian_repair",
      omics_sentinel: "omics_sentinel",
      auxin_navigator: "auxin_navigator",
      epigenome_weaver: "epigenome_weaver",
      hypoxia_channel: "hypoxia_channel",
      hormone_herald: "hormone_herald",
      ros_alchemist: "ros_alchemist",
      cellwall_architect: "cellwall_architect",
      chaperone_shield: "chaperone_shield",
    };
    const key = MAP[arch] || "omics_sentinel";
    return `assets/astro_botanica/cast_archetypes/${key}.webp`;
  }

  function renderCastPortraitSVG(actor, volume) {
    const W = 220;
    const H = 220;
    const pal = getPalette(volume || {});
    const sym = (actor && (actor.symbol || actor.name)) || "ACTOR";
    const arch = (actor && actor.archetype) || "omics_sentinel";
    const uid = "cp_" + hashStr(sym + "_" + arch + "_" + (volume ? volume.volume : 0));
    const assetHref = resolveCastPortraitAsset(actor, volume);

    const archMeta = {
      scientist_crew: { bg: "#07192b", ring: "#38bdf8", badge: "CREW / PI" },
      crop_cultivar: { bg: "#052418", ring: "#34d399", badge: "PHYTONAUT" },
      guardian_repair: { bg: "#1b092e", ring: "#c084fc", badge: "DNA GUARDIAN" },
      epigenome_weaver: { bg: "#08142c", ring: "#38bdf8", badge: "5mC WEAVER" },
      photoreceptor: { bg: "#210828", ring: "#f472b6", badge: "PHOTON SENSOR" },
      auxin_navigator: { bg: "#130d2e", ring: "#fbbf24", badge: "0g NAVIGATOR" },
      cellwall_architect: { bg: "#062121", ring: "#2dd4bf", badge: "WALL ARCHITECT" },
      chaperone_shield: { bg: "#260f09", ring: "#fb923c", badge: "HSP SHIELD" },
      ros_alchemist: { bg: "#171807", ring: "#facc15", badge: "ROS ALCHEMIST" },
      hypoxia_channel: { bg: "#051b2c", ring: "#22d3ee", badge: "O2 CHANNEL" },
      hormone_herald: { bg: "#06261a", ring: "#4ade80", badge: "SIGNAL HERALD" },
      omics_sentinel: { bg: "#0b1329", ring: "#818cf8", badge: "OMICS SENTINEL" },
    }[arch] || { bg: "#0b1329", ring: pal.accent, badge: "STUDY ACTOR" };

    return `
      <svg viewBox="0 0 ${W} ${H}" class="ab-cast-portrait-svg" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${esc(sym)} character portrait">
        ${buildDefs(uid, pal)}
        <clipPath id="clip-${uid}"><rect x="4" y="4" width="${W - 8}" height="${H - 8}" rx="12" /></clipPath>
        <g clip-path="url(#clip-${uid})">
          <rect width="${W}" height="${H}" fill="${archMeta.bg}" />
          <image href="${assetHref}" x="0" y="0" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice" />
          <rect x="0" y="0" width="${W}" height="${H}" fill="url(#scrim-bot-${uid})" opacity="0.45" />
          <rect x="10" y="10" width="${Math.min(148, archMeta.badge.length * 7.6 + 24)}" height="21" rx="5" fill="rgba(6,9,15,0.86)" stroke="${archMeta.ring}" stroke-width="1.4" />
          <text x="19" y="24" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="900" fill="#f8fafc" letter-spacing="0.4">${esc(archMeta.badge)}</text>
        </g>
        <rect x="4" y="4" width="${W - 8}" height="${H - 8}" rx="12" fill="none" stroke="${archMeta.ring}" stroke-width="3" />
      </svg>
    `;
  }

  /* ============================================================================
   * 270 ACT KEY-ART ILLUSTRATION COMPOSITOR (1400x788 — 3 Acts x 90 Volumes)
   * ============================================================================ */

  function renderActKeyArt(volume, actObj) {
    const W = 1400;
    const H = 788;
    const actNum = (actObj && actObj.act_num) || 1;
    const uid = "act_" + volume.volume + "_" + actNum;
    const seed = hashStr(volume.accession + "_act_" + actNum);
    const pal = getPalette(volume);
    const leadScene = (actObj && actObj.lead_scene) || (actNum === 1 ? "rocket_launch" : actNum === 2 ? "dna_chromatin_repair" : "omics_sequencer");
    const syms = (actObj && actObj.cast_symbols) || [];

    // Left cinematic action arena + Right character/molecular montage
    const splitX = 835;
    const domainLow = (volume.study_domain || "").toLowerCase();
    const cameoId =
      actNum === 1
        ? volume.world === "Ground Analog"
          ? "doc-b"
          : "astra"
        : actNum === 2
        ? domainLow.includes("regolith") || domainLow.includes("fungi")
          ? "myco"
          : domainLow.includes("gravity") || domainLow.includes("root")
          ? "statolith"
          : "sprout"
        : "pixel";
    const rightHero =
      actNum === 1
        ? `<g transform="translate(1110, 445)">${renderAstronautRig(uid, pal, 1.92, "fixation")}</g>`
        : actNum === 2
        ? `<g transform="translate(1115, 405)">${renderBotanicalHero(volume, uid, pal, 1.02)}</g>`
        : `<g transform="translate(1095, 455)">${renderScientistRig(uid, pal, 1.98)}</g>`;

    const symPills = syms
      .slice(0, 3)
      .map(
        (s, idx) => `
        <g transform="translate(${46 + idx * 178}, ${H - 86})">
          <rect width="166" height="32" rx="6" fill="rgba(9,13,22,0.9)" stroke="${pal.accent2}" stroke-width="2" />
          <text x="14" y="21" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="900" fill="#ffffff">🧬 ${esc(trunc(s, 14))}</text>
        </g>
      `
      )
      .join("");

    return `
      <svg class="ab-act-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="Volume ${volume.volume} Act ${actNum} Key Art">
        ${buildDefs(uid, pal)}
        <defs>
          <clipPath id="act-left-${uid}"><polygon points="18,18 ${splitX + 55},18 ${splitX - 55},${H - 18} 18,${H - 18}" /></clipPath>
          <clipPath id="act-right-${uid}"><polygon points="${splitX + 67},18 ${W - 18},18 ${W - 18},${H - 18} ${splitX - 43},${H - 18}" /></clipPath>
          <clipPath id="act-cameo-${uid}"><circle cx="1272" cy="642" r="78" /></clipPath>
        </defs>
        <rect width="${W}" height="${H}" fill="#09090b" />

        <!-- Left Panoramic Mission Scene -->
        <g clip-path="url(#act-left-${uid})">
          ${renderScene(leadScene, splitX + 70, H, volume, { page_label: "Act" + actNum }, uid, pal, seed, "left")}
          ${symPills}
        </g>

        <!-- Right Dramatic Character / Botanical Spotlight -->
        <g clip-path="url(#act-right-${uid})">
          ${renderWorldBackdrop(volume.world || "ISS", W, H, uid, pal, seed + 99)}
          <rect width="${W}" height="${H}" fill="url(#dots-light-${uid})" opacity="0.38" />
          ${renderKirbyKrackle(1115, 420, 215, 16, seed + 55, pal.accent)}
          ${rightHero}
          <rect width="${W}" height="${H}" fill="url(#vignette-${uid})" pointer-events="none" />
          <!-- Bespoke Collector Cast Portrait Cameo -->
          <circle cx="1272" cy="642" r="84" fill="#09090b" stroke="${pal.glow}" stroke-width="3.5" />
          <g clip-path="url(#act-cameo-${uid})">
            <image href="assets/cast/${cameoId}.webp" x="1194" y="564" width="156" height="156" preserveAspectRatio="xMidYMid slice" />
          </g>
          <circle cx="1272" cy="642" r="78" fill="none" stroke="${pal.accent}" stroke-width="2.5" />
        </g>

        <!-- Diagonal Sumi-Ink Lightning Divider -->
        <line x1="${splitX + 61}" y1="18" x2="${splitX - 49}" y2="${H - 18}" stroke="#f8fafc" stroke-width="6" />

        <!-- Top-Left Act Crest Banner -->
        <g transform="translate(42, 38)">
          <rect width="585" height="74" rx="8" fill="rgba(6,9,15,0.92)" stroke="${pal.accent}" stroke-width="2.5" />
          <text x="20" y="30" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="900" fill="${pal.glow}">
            VOL. ${String(volume.volume).padStart(2, "0")} (${esc(volume.accession)}) · PAGES ${esc((actObj && actObj.page_range) || "1–10")}
          </text>
          <text x="20" y="56" font-family="system-ui, -apple-system, sans-serif" font-size="20" font-weight="900" fill="#ffffff">
            ${esc(trunc((actObj && actObj.title) || ("Act " + actNum), 44))}
          </text>
        </g>

        <rect x="18" y="18" width="${W - 36}" height="${H - 36}" rx="8" fill="none" stroke="${pal.accent}" stroke-width="4" opacity="0.9" />
      </svg>
    `;
  }

  /* ============================================================================
   * MULTI-LAYOUT INTERIOR SPREAD ENGINE (1400x788)
   * ============================================================================ */

  function renderPanelBadge(x, y, text, pal) {
    const w = Math.min(340, Math.max(135, text.length * 7.8 + 30));
    return `
      <g transform="translate(${x}, ${y})">
        <rect x="2" y="2" width="${w}" height="26" rx="4" fill="rgba(0,0,0,0.45)" />
        <rect width="${w}" height="26" rx="4" fill="rgba(6,9,15,0.92)" stroke="${pal.accent}" stroke-width="1.6" />
        <rect x="0" y="0" width="4.5" height="26" rx="2" fill="${pal.accent}" />
        <text x="14" y="17" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="800" fill="${pal.glow}">${esc(text)}</text>
      </g>
    `;
  }

  function renderPanelDropShadow(x, y, w, h) {
    return `<rect x="${x + 6}" y="${y + 6}" width="${w}" height="${h}" fill="rgba(9,9,11,0.22)" />`;
  }

  function renderPanelInkFrame(w, h) {
    return `
      <rect width="${w}" height="${h}" fill="none" stroke="#09090b" stroke-width="5.5" />
      <rect x="4" y="4" width="${w - 8}" height="${h - 8}" fill="none" stroke="#ffffff" stroke-opacity="0.28" stroke-width="1.3" />
      <path d="M 10 26 L 10 10 L 26 10 M ${w - 26} 10 L ${w - 10} 10 L ${w - 10} 26 M 10 ${h - 26} L 10 ${h - 10} L 26 ${h - 10} M ${w - 26} ${h - 10} L ${w - 10} ${h - 10} L ${w - 10} ${h - 26}" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="2" />
    `;
  }

  function renderMangaPageSpread(volume, page) {
    const W = 1400;
    const H = 788;
    const uid = "p_" + volume.volume + "_" + String(page.page_label || "1").replace(/[^a-zA-Z0-9]/g, "_");
    const seed = hashStr(volume.accession + "_" + (page.page_label || "1"));
    const pal = getPalette(volume);
    const vis = page.visual || {};
    const layoutMode = vis.layout_mode || "split-2";
    const scenes = vis.panel_scenes && vis.panel_scenes.length ? vis.panel_scenes : ["root_statoliths", "omics_sequencer", "astronaut_kft"];
    const panels = page.panels || [];
    const shotLabel = (idx) => {
      const p = panels[idx];
      if (!p) return `PANEL ${idx + 1}`;
      return trunc(`PANEL ${p.panel_number || idx + 1}${p.shot ? " · " + p.shot.toUpperCase() : ""}`, 38);
    };

    // 1. FULL-BLEED FLAGSHIP SPLASH (1400x788)
    if (layoutMode === "splash") {
      const castChips = (volume.molecular_cast || []).slice(0, 3);
      return `
        <svg class="manga-svg-spread" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="Splash Spread Page ${esc(page.page_label)}">
          ${buildDefs(uid, pal)}
          <defs>
            <clipPath id="cp-splash-${uid}"><rect x="18" y="18" width="${W - 36}" height="${H - 36}" rx="6" /></clipPath>
          </defs>
          <rect width="${W}" height="${H}" fill="#09090b" />
          <g clip-path="url(#cp-splash-${uid})">
            ${renderScene(scenes[0], W, H, volume, page, uid, pal, seed, "splash")}
            <!-- Bottom-Left Flagship Mission Telemetry Strip (Unobstructed by right-side speech balloons) -->
            <g transform="translate(42, ${H - 104})">
              <rect width="540" height="64" rx="8" fill="rgba(6,9,15,0.9)" stroke="${pal.accent}" stroke-width="2.2" />
              <text x="18" y="25" font-family="'JetBrains Mono', monospace" font-size="12.5" font-weight="900" fill="${pal.glow}">FLAGSHIP SPLASH · PAGE ${esc(page.page_label)} · ${esc(trunc((page.page_title || volume.title).toUpperCase(), 34))}</text>
              <text x="18" y="47" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700" fill="#cbd5e1">${esc(volume.accession)} · ${esc(volume.world || "ISS")} · ${esc(trunc(volume.organism_short || volume.organism || "", 36))}</text>
            </g>
            ${castChips
              .map(
                (c, i) => `
                <g transform="translate(${42 + i * 176}, ${H - 144})">
                  <rect width="166" height="28" rx="5" fill="rgba(9,13,22,0.88)" stroke="${c.direction === "up" ? "#34d399" : c.direction === "down" ? "#fb7185" : pal.accent2}" stroke-width="1.8" />
                  <text x="12" y="18" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="900" fill="#ffffff">🧬 ${esc(trunc(c.symbol, 15))}</text>
                </g>
              `
              )
              .join("")}
          </g>
          <rect x="18" y="18" width="${W - 36}" height="${H - 36}" rx="6" fill="none" stroke="#f8fafc" stroke-width="4" opacity="0.85" />
        </svg>
      `;
    }

    // 2. QUANTITATIVE DEBRIEF INFOGRAPHIC SPREAD (Pages 31–32)
    if (layoutMode === "infographic") {
      const L = { x: 26, y: 26, w: 660, h: 736 };
      const R = { x: 706, y: 26, w: 668, h: 736 };
      return `
        <svg class="manga-svg-spread" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="Mission Debrief Spread Page ${esc(page.page_label)}">
          ${buildDefs(uid, pal)}
          <defs>
            <clipPath id="cp-il-${uid}"><rect x="0" y="0" width="${L.w}" height="${L.h}" /></clipPath>
            <clipPath id="cp-ir-${uid}"><rect x="0" y="0" width="${R.w}" height="${R.h}" /></clipPath>
          </defs>
          <rect width="${W}" height="${H}" fill="#f8f7f2" />
          ${renderPanelDropShadow(L.x, L.y, L.w, L.h)}
          ${renderPanelDropShadow(R.x, R.y, R.w, R.h)}
          <g transform="translate(${L.x}, ${L.y})">
            <g clip-path="url(#cp-il-${uid})">
              ${renderScientificTelemetryPanel(volume, uid, pal, L.w, L.h)}
            </g>
            ${renderPanelInkFrame(L.w, L.h)}
          </g>
          <g transform="translate(${R.x}, ${R.y})">
            <g clip-path="url(#cp-ir-${uid})">
              ${renderScene(scenes[0], R.w, R.h, volume, page, uid, pal, seed + 101, "right")}
              ${renderPanelBadge(18, 18, "SYNTHESIS · " + trunc((page.page_title || "MISSION DEBRIEF").toUpperCase(), 28), pal)}
            </g>
            ${renderPanelInkFrame(R.w, R.h)}
          </g>
        </svg>
      `;
    }

    // 3. MANGA-3-WIDE (Wide Top Cinema Panel + 2 Split Bottom Action Panels)
    if (layoutMode === "manga-3-wide") {
      const P1 = { x: 26, y: 26, w: 1348, h: 354 };
      const P2 = { x: 26, y: 398, w: 664, h: 364 };
      const P3 = { x: 708, y: 398, w: 666, h: 364 };
      return `
        <svg class="manga-svg-spread" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="3-Panel Wide Spread Page ${esc(page.page_label)}">
          ${buildDefs(uid, pal)}
          <defs>
            <clipPath id="cp-w1-${uid}"><rect x="0" y="0" width="${P1.w}" height="${P1.h}" /></clipPath>
            <clipPath id="cp-w2-${uid}"><rect x="0" y="0" width="${P2.w}" height="${P2.h}" /></clipPath>
            <clipPath id="cp-w3-${uid}"><rect x="0" y="0" width="${P3.w}" height="${P3.h}" /></clipPath>
          </defs>
          <rect width="${W}" height="${H}" fill="#f8f7f2" />
          ${renderPanelDropShadow(P1.x, P1.y, P1.w, P1.h)}
          ${renderPanelDropShadow(P2.x, P2.y, P2.w, P2.h)}
          ${renderPanelDropShadow(P3.x, P3.y, P3.w, P3.h)}
          <g transform="translate(${P1.x}, ${P1.y})">
            <g clip-path="url(#cp-w1-${uid})">
              ${renderScene(scenes[0], P1.w, P1.h, volume, page, uid, pal, seed + 11, "top-wide")}
              ${renderPanelBadge(18, P1.h - 40, shotLabel(0), pal)}
            </g>
            ${renderPanelInkFrame(P1.w, P1.h)}
          </g>
          <g transform="translate(${P2.x}, ${P2.y})">
            <g clip-path="url(#cp-w2-${uid})">
              ${renderScene(scenes[1] || scenes[0], P2.w, P2.h, volume, page, uid, pal, seed + 37, "left")}
              ${renderPanelBadge(18, 16, shotLabel(1), pal)}
            </g>
            ${renderPanelInkFrame(P2.w, P2.h)}
          </g>
          <g transform="translate(${P3.x}, ${P3.y})">
            <g clip-path="url(#cp-w3-${uid})">
              ${renderScene(scenes[2] || scenes[1] || scenes[0], P3.w, P3.h, volume, page, uid, pal, seed + 73, "right-bot")}
              ${renderPanelBadge(18, 16, shotLabel(2), pal)}
            </g>
            ${renderPanelInkFrame(P3.w, P3.h)}
          </g>
        </svg>
      `;
    }

    // 4. MANGA-3-TALL (Tall Left Hero Panel + 2 Stacked Right Action Panels)
    if (layoutMode === "manga-3-tall") {
      const P1 = { x: 26, y: 26, w: 598, h: 736 };
      const P2 = { x: 642, y: 26, w: 732, h: 358 };
      const P3 = { x: 642, y: 402, w: 732, h: 360 };
      return `
        <svg class="manga-svg-spread" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="3-Panel Tall Spread Page ${esc(page.page_label)}">
          ${buildDefs(uid, pal)}
          <defs>
            <clipPath id="cp-t1-${uid}"><rect x="0" y="0" width="${P1.w}" height="${P1.h}" /></clipPath>
            <clipPath id="cp-t2-${uid}"><rect x="0" y="0" width="${P2.w}" height="${P2.h}" /></clipPath>
            <clipPath id="cp-t3-${uid}"><rect x="0" y="0" width="${P3.w}" height="${P3.h}" /></clipPath>
          </defs>
          <rect width="${W}" height="${H}" fill="#f8f7f2" />
          ${renderPanelDropShadow(P1.x, P1.y, P1.w, P1.h)}
          ${renderPanelDropShadow(P2.x, P2.y, P2.w, P2.h)}
          ${renderPanelDropShadow(P3.x, P3.y, P3.w, P3.h)}
          <g transform="translate(${P1.x}, ${P1.y})">
            <g clip-path="url(#cp-t1-${uid})">
              ${renderScene(scenes[0], P1.w, P1.h, volume, page, uid, pal, seed + 19, "left-tall")}
              ${renderPanelBadge(18, P1.h - 42, shotLabel(0), pal)}
            </g>
            ${renderPanelInkFrame(P1.w, P1.h)}
          </g>
          <g transform="translate(${P2.x}, ${P2.y})">
            <g clip-path="url(#cp-t2-${uid})">
              ${renderScene(scenes[1] || scenes[0], P2.w, P2.h, volume, page, uid, pal, seed + 53, "right-top")}
              ${renderPanelBadge(18, 16, shotLabel(1), pal)}
            </g>
            ${renderPanelInkFrame(P2.w, P2.h)}
          </g>
          <g transform="translate(${P3.x}, ${P3.y})">
            <g clip-path="url(#cp-t3-${uid})">
              ${renderScene(scenes[2] || scenes[1] || scenes[0], P3.w, P3.h, volume, page, uid, pal, seed + 89, "right-bot")}
              ${renderPanelBadge(18, 16, shotLabel(2), pal)}
            </g>
            ${renderPanelInkFrame(P3.w, P3.h)}
          </g>
        </svg>
      `;
    }

    // 5. SPLIT-2 (Bold Side-by-Side 2-Panel Flagship Duel)
    const P1 = { x: 26, y: 26, w: 664, h: 736 };
    const P2 = { x: 708, y: 26, w: 666, h: 736 };
    return `
      <svg class="manga-svg-spread" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%" role="img" aria-label="2-Panel Split Spread Page ${esc(page.page_label)}">
        ${buildDefs(uid, pal)}
        <defs>
          <clipPath id="cp-s1-${uid}"><rect x="0" y="0" width="${P1.w}" height="${P1.h}" /></clipPath>
          <clipPath id="cp-s2-${uid}"><rect x="0" y="0" width="${P2.w}" height="${P2.h}" /></clipPath>
        </defs>
        <rect width="${W}" height="${H}" fill="#f8f7f2" />
        ${renderPanelDropShadow(P1.x, P1.y, P1.w, P1.h)}
        ${renderPanelDropShadow(P2.x, P2.y, P2.w, P2.h)}
        <g transform="translate(${P1.x}, ${P1.y})">
          <g clip-path="url(#cp-s1-${uid})">
            ${renderScene(scenes[0], P1.w, P1.h, volume, page, uid, pal, seed + 23, "left")}
            ${renderPanelBadge(18, P1.h - 42, shotLabel(0), pal)}
          </g>
          ${renderPanelInkFrame(P1.w, P1.h)}
        </g>
        <g transform="translate(${P2.x}, ${P2.y})">
          <g clip-path="url(#cp-s2-${uid})">
            ${renderScene(scenes[1] || scenes[0], P2.w, P2.h, volume, page, uid, pal, seed + 67, "right")}
            ${renderPanelBadge(18, 18, shotLabel(1), pal)}
          </g>
          ${renderPanelInkFrame(P2.w, P2.h)}
        </g>
      </svg>
    `;
  }

  window.AstroBotanicaArtStudio = {
    renderMangaCover: renderMangaCover,
    renderCoverSVG: renderMangaCover,
    renderCastPortraitSVG: renderCastPortraitSVG,
    renderActKeyArt: renderActKeyArt,
    renderMangaPageSpread: renderMangaPageSpread,
    renderSpreadSVG: function (volume, pageNum, pageObj) {
      const p =
        pageObj ||
        (volume.pages && volume.pages[Math.max(0, (pageNum || 1) - 1)]) || {
          page_label: String(pageNum || 1),
        };
      return renderMangaPageSpread(volume, p);
    },
  };
})();
