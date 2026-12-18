/* MS 408 Workshop Forensics — Interactive Word-Chart & Layout Engine */
let FORENSIC_DATA = null;
let currentTraceLines = {};
let activeLineKey = null;
let activeWordIdx = 0;
let activeChartMode = "B";
let simulatedParagraph = []; // Flat list of word items across a 3-line mini-paragraph
let autoWalkTimer = null;

const OP_LABELS = {
  "0_DIAGRAM_LABEL_OR_RING": "Diagram / Wheel Label Cell",
  "1_PAR_TOP_LINE_PLUME": "Rule 1 · Paragraph Top-Line Tall Gallows Plume (p- / f-)",
  "2_LINE_LEFT_MARGIN_OPENER": "Rule 2 · Fresh New-Line Opener After Right-Margin Memory Wipe",
  "3_CARRY_HOOK_SH_TO_QO": "Rule 3 · Within-Line Carry Hook (prev sh- triggers qo-)",
  "4_SAMELINE_VARIATIO_TOGGLE": "Rule 4 · Same-Line Aesthetic Variatio Toggle (e↔ee / i↔ii)",
  "5_LOCAL_CHART_WALK_STEP": "Rule 5 · Local 1–2 Square Step Across the Chart",
  "6_RIGHT_MARGIN_CADENCE": "Rule 6 · Right-Margin Line Closer (-am / -dy / -y / -ol) + Memory Wipe",
  "7_FREE_ANCHOR_CELL_CHOICE": "Free Anchor Jump · Scribe Picks a Fresh Square on the Chart",
};

const DEFAULT_QUIRES = [
  { quire: "Step A1 · Quire 5A (E)", bound: "f35r–f38v", hands: "Hand 1", chart: "Table A Start", note: "Earliest Scribe 1 Table A batch — inner 2 calfskin sheets later wrapped inside Hand 2 sheets at binding." },
  { quire: "Step A2–A3 · Quires 2 & 3 (B–C)", bound: "f9r–f24v", hands: "Hand 1", chart: "Table A", note: "Continuous Scribe 1 botanical sheets; blind solver reunites outer wrapper f24v <-> f17r (15 pages apart)." },
  { quire: "Step A4–A5 · Quires 6A & 4A (F, D)", bound: "f25–32, f42–47", hands: "Hand 1", chart: "Table A", note: "Pure Hand 1 calfskins later interleaved with Hand 2/5 Table B skins; blind solver reunites f25v <-> f32v (14 pp apart)." },
  { quire: "Step A6 · Quire 1 (A — Opening Page)", bound: "f1r–f8v", hands: "Hand 1", chart: "Table A (Mid/Late)", note: "Quire 1 lands mid-campaign (#6/12) and f1r's text-only preface sheet matches late Pharmacy pages rather than Day 1." },
  { quire: "Step A7–A9 · Quires 7A, 17A, 15[O], 19[S]", bound: "f49–56, f87–102", hands: "Hand 1", chart: "Table A Late", note: "f49v's 3×6-symbol strip marks the midpoint transition from Botanical plants into Pharmacy jar pages." },
  { quire: "Rosetta Hub · Quire 8 (H)", bound: "f57r–f66v", hands: "Hands 1, 3, 5", chart: "A <-> B Bridge", note: "f57+f66 pairs Hand 1's 4×17 wheel with Hand 5's 34-slot key; f58+f65 shares one physical skin under Scribe 3." },
  { quire: "Step B2–B6 · Herbal B & Quire 14[N] Rosettes", bound: "Q4B, Q6B, Q14[N], Q5B, Q7B, Q17B", hands: "Hands 2, 3, 5", chart: "Table B Early", note: "18/18 intact mixed-herbal bifolios are pure single-table skins drafted separately on Table B, then nested together at binding." },
  { quire: "Step B7 · Quire 20 (T — Starred Recipes)", bound: "f103r–f116v", hands: "Hands 2 & 3", chart: "Table B Late", note: "Scribe 2 hands wet pen to Scribe 3 at f115r Line 13; blind solver reunites outer wrapper f103v <-> f116r (21 pp apart)." },
  { quire: "Step B8 · Quire 13 (M — Bathhouse Pages)", bound: "f75r–f84v", hands: "Hand 2", chart: "Table B Peak", note: "Scribe 2 writes 9/9 Table B prefix headers down f76r's margin; blind solver reunites f76v <-> f83r (13 pp apart)." },
  { quire: "Wheels · Quires 9–12 (I–L — Astro/Zodiac)", bound: "f67r–f73v", hands: "Hand 4", chart: "Wheel Walk", note: "Preserved in March-start calendar sequence (Pisces -> Sagittarius), walking step-by-step around each ring." },
];

function escapeHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderCipherBars(benchmarks) {
  const box = document.getElementById("cipher-bars-container");
  if (!box || !Array.isArray(benchmarks)) return;
  box.innerHTML = benchmarks
    .map((b) => {
      const cW = Math.max(2, Math.min(100, Number(b.control_pct) || 0));
      const vW = Math.max(2, Math.min(100, Number(b.voynich_pct) || 0));
      const nW = Math.max(2, Math.min(100, Number(b.scrambled_null_pct) || 0));
      return `
      <div class="bar-item">
        <div class="bar-label-row">
          <span class="bar-title">${escapeHtml(b.plain_label)}</span>
          <span class="bar-note">${escapeHtml(b.public_tag || "")}</span>
        </div>
        <div class="dual-bars">
          <div class="bar-track-row">
            <span class="bar-track-tag">Blind 15c Control</span>
            <div class="bar-track"><div class="bar-fill fill-control" style="width:${cW}%"></div></div>
            <span class="bar-val" style="color:var(--verdigris)">${cW.toFixed(1)}%</span>
          </div>
          <div class="bar-track-row">
            <span class="bar-track-tag">Voynich Manuscript</span>
            <div class="bar-track"><div class="bar-fill fill-voynich" style="width:${vW}%"></div></div>
            <span class="bar-val" style="color:var(--rubric)">${Number(b.voynich_pct).toFixed(1)}%</span>
          </div>
          <div class="bar-track-row">
            <span class="bar-track-tag">Scrambled Gibberish</span>
            <div class="bar-track"><div class="bar-fill fill-null" style="width:${nW}%"></div></div>
            <span class="bar-val" style="color:var(--ink-soft)">${Number(b.scrambled_null_pct).toFixed(1)}%</span>
          </div>
        </div>
      </div>`;
    })
    .join("");
}

function renderLineWrapBars(lw) {
  const box = document.getElementById("linewrap-bars-container");
  if (!box || !lw || !Array.isArray(lw.real_books_vs_voynich_retention)) return;
  box.innerHTML = lw.real_books_vs_voynich_retention
    .map((item) => {
      const pct = Number(item.retention_pct) || 0;
      const ratio = pct / 100.0;
      const scaled = Math.max(1.5, Math.min(100, (pct / 115.0) * 100.0));
      const fillClass = item.is_voynich ? "fill-voynich" : "fill-control";
      const color = item.is_voynich ? "var(--rubric)" : "var(--verdigris)";
      const labelVal = item.is_voynich && pct <= 0.5 ? `${ratio.toFixed(2)}× (reset)` : `${ratio.toFixed(2)}× normal`;
      return `
      <div class="bar-item" style="padding-top:0.55rem;">
        <div class="bar-track-row linewrap-track-row">
          <span class="bar-track-tag" style="font-weight:${item.is_voynich ? "700" : "500"}; color:${item.is_voynich ? "var(--rubric)" : "var(--ink)"};">${escapeHtml(item.book)}</span>
          <div class="bar-track" title="1.00× = identical grammar strength across line breaks as inside a line"><span class="bar-1x-marker" title="1.00× normal mid-line grammar"></span><div class="bar-fill ${fillClass}" style="width:${scaled.toFixed(1)}%"></div></div>
          <span class="bar-val" style="color:${color}">${escapeHtml(labelVal)}</span>
        </div>
      </div>`;
    })
    .join("");
}

function getActiveChartObj(mode) {
  if (!FORENSIC_DATA || !FORENSIC_DATA.master_charts) return null;
  const mc = FORENSIC_DATA.master_charts;
  if (mode === "A1" && mc.table_A_hand1) return mc.table_A_hand1;
  if (mode === "A" || mode === "A1") return mc.table_A;
  if (mode === "B2" && mc.table_B_hand2) return mc.table_B_hand2;
  if (mode === "B3" && mc.table_B_hand3) return mc.table_B_hand3;
  return mc.table_B;
}

const JS_TABLE_A_PREFIXES = ["f", "p", "cth", "ckh", "t", "k", "ch", "sh", "qo", "o", "ot", "ok", "d", "s", "y", "BARE"];
const JS_TABLE_A_COLS = [
  "-aiin", "-iin", "-ol", "-or", "-al", "-ar", "-air/-iir", "-am/-an",
  "-y", "-dy", "-ey/-eey", "-chy/-cthy", "-ky/-ty", "-s/-ys", "-o/-eo", "-other"
];
const JS_TABLE_B_PREFIXES = ["p", "f", "t", "k", "ch", "sh", "l", "qo", "o", "ok", "ot", "d", "y", "s", "r", "BARE"];
const JS_TABLE_B_COLS = [
  "k+edy", "k+eedy", "k+eey", "k+ey", "t+edy/eey", "ch/sh+edy", "ch/sh+dy/y",
  "-edy/-eedy", "-dy", "-ey/-eey", "-y", "-aiin/-ain", "-ol", "-or", "-al/-ar", "-am/-other"
];
const JS_PURE_BARE = new Set([
  "ol", "or", "al", "ar", "am", "an", "aiin", "ain", "iin", "in",
  "dy", "ey", "eey", "edy", "eedy", "y", "s", "o", "r", "l"
]);
const JS_ENDINGS_LIST = [
  "aiin", "eedy", "cthy", "ain", "iin", "edy", "eey", "chy", "ys", "ey", "dy",
  "ol", "or", "al", "ar", "am", "an", "ir", "ky", "ty", "eo", "y", "s", "o", "d", "l", "r", "m", "n"
];

function parseCleanThreePartsJS(word, mode) {
  const isA = String(mode || "B").startsWith("A");
  const prefixes = isA ? JS_TABLE_A_PREFIXES : JS_TABLE_B_PREFIXES;
  const cols = isA ? JS_TABLE_A_COLS : JS_TABLE_B_COLS;
  const orderedPrefs = prefixes.filter((p) => p !== "BARE").sort((a, b) => b.length - a.length);

  let pref = "BARE";
  let rem = word;
  if (!JS_PURE_BARE.has(word)) {
    for (const p of orderedPrefs) {
      if (word.startsWith(p) && word.length > p.length) {
        if (
          !isA &&
          (p === "ok" || p === "ot") &&
          word.length >= 4 &&
          ["edy", "eedy", "eey", "ey", "aiin", "ain", "al", "ar", "ol", "or", "y", "dy"].includes(word.slice(2))
        ) {
          pref = "o";
          rem = word.slice(1);
          break;
        }
        pref = p;
        rem = word.slice(p.length);
        break;
      }
    }
  }

  let endStr = rem;
  let coreStr = "";
  for (const e of JS_ENDINGS_LIST) {
    if (rem.endsWith(e) && rem.length >= e.length) {
      endStr = e;
      coreStr = rem.slice(0, rem.length - e.length);
      break;
    }
  }

  let colName = "-other";
  if (isA) {
    if (rem.endsWith("aiin")) colName = "-aiin";
    else if ((rem.endsWith("iin") || rem.endsWith("in")) && !rem.endsWith("aiin")) colName = "-iin";
    else if (rem.endsWith("ol")) colName = "-ol";
    else if (rem.endsWith("or")) colName = "-or";
    else if (rem.endsWith("al")) colName = "-al";
    else if (rem.endsWith("ar")) colName = "-ar";
    else if (rem.endsWith("air") || rem.endsWith("iir") || rem.endsWith("ir")) colName = "-air/-iir";
    else if (rem.endsWith("am") || rem.endsWith("an") || rem.endsWith("m") || rem.endsWith("n")) colName = "-am/-an";
    else if (rem.endsWith("chy") || rem.endsWith("cthy") || rem.endsWith("ckhy")) colName = "-chy/-cthy";
    else if (rem.endsWith("ky") || rem.endsWith("ty")) colName = "-ky/-ty";
    else if (rem.endsWith("dy")) colName = "-dy";
    else if (rem.endsWith("eey") || rem.endsWith("ey")) colName = "-ey/-eey";
    else if (rem.endsWith("y")) colName = "-y";
    else if (rem.endsWith("ys") || rem.endsWith("s")) colName = "-s/-ys";
    else if (rem.endsWith("eo") || rem.endsWith("o")) colName = "-o/-eo";
    else colName = "-other";
  } else {
    if (coreStr === "k" && endStr === "edy") colName = "k+edy";
    else if (coreStr === "k" && endStr === "eedy") colName = "k+eedy";
    else if (coreStr === "k" && endStr === "eey") colName = "k+eey";
    else if (coreStr === "k" && endStr === "ey") colName = "k+ey";
    else if (coreStr.startsWith("t") && ["edy", "eedy", "eey", "ey"].includes(endStr)) colName = "t+edy/eey";
    else if (
      (["ch", "sh", "pch", "kch", "tch"].includes(coreStr) || ((pref === "ch" || pref === "sh") && coreStr === "")) &&
      (endStr === "edy" || endStr === "eedy")
    ) {
      colName = "ch/sh+edy";
    } else if (
      (["ch", "sh", "pch", "cphh", "ckh"].includes(coreStr) || ((pref === "ch" || pref === "sh") && coreStr === "")) &&
      (endStr === "dy" || endStr === "y")
    ) {
      colName = "ch/sh+dy/y";
    } else if (rem.endsWith("eedy") || rem.endsWith("edy")) colName = "-edy/-eedy";
    else if (rem.endsWith("dy")) colName = "-dy";
    else if (rem.endsWith("eey") || rem.endsWith("ey")) colName = "-ey/-eey";
    else if (rem.endsWith("y")) colName = "-y";
    else if (rem.endsWith("aiin") || rem.endsWith("ain") || rem.endsWith("iin") || rem.endsWith("in")) colName = "-aiin/-ain";
    else if (rem.endsWith("ol")) colName = "-ol";
    else if (rem.endsWith("or")) colName = "-or";
    else if (rem.endsWith("al") || rem.endsWith("ar")) colName = "-al/-ar";
    else colName = "-am/-other";
  }

  return { r: prefixes.indexOf(pref), c: cols.indexOf(colName) };
}

function renderMasterGrid(mode, activeCoord, prevCoord, exactWordOverride) {
  const tableEl = document.getElementById("master-cheat-grid");
  const titleEl = document.getElementById("grid-caption-title");
  const chart = getActiveChartObj(mode);
  if (!tableEl || !chart || !Array.isArray(chart.grid_16_by_16_preview)) return;

  if (titleEl) {
    if (mode === "A" || mode === "A1") {
      titleEl.textContent = "Reconstructed Table A (Scribe 1 Empirical Chart — 16 Prefix Rows × 16 Stem+Ending Columns)";
    } else if (mode === "B2") {
      titleEl.textContent = "Reconstructed Table B · Scribe 2 Empirical Frequencies (Bathhouse & Herbal-B — 16 × 16)";
    } else if (mode === "B3") {
      titleEl.textContent = "Reconstructed Table B · Scribe 3 Empirical Frequencies (Starred Recipes — 16 × 16)";
    } else {
      titleEl.textContent = "Reconstructed Table B (Scribes 2 & 3 Master Chart — 16 Prefix Rows × 16 Stem+Ending Columns)";
    }
  }

  const cols = chart.col_axis_top_core_endings || [];
  let html = "<thead><tr><th>Prefix \\ Stem+End</th>";
  cols.forEach((col) => {
    html += `<th>${escapeHtml(col)}</th>`;
  });
  html += "</tr></thead><tbody>";

  chart.grid_16_by_16_preview.forEach((rowObj, rIdx) => {
    const pLabel = rowObj.prefix_row === "BARE" ? "(bare)" : `${rowObj.prefix_row}-`;
    html += `<tr><td class="row-hdr">${escapeHtml(pLabel)}</td>`;
    (rowObj.cells || []).forEach((cellVal, cIdx) => {
      let cls = "";
      const isAct = activeCoord && activeCoord.r === rIdx && activeCoord.c === cIdx;
      const isPrev = !isAct && prevCoord && prevCoord.r === rIdx && prevCoord.c === cIdx;
      if (isAct) cls = "cell-active";
      else if (isPrev) cls = "cell-prev";

      const exemplar = cellVal === "." ? "·" : cellVal.replace(/\(\d+\)$/, "");
      let displayHtml = escapeHtml(exemplar);
      let titleText = `Most common word in bucket: ${cellVal}`;
      if (isAct && exactWordOverride && exactWordOverride !== exemplar) {
        displayHtml = `<span style="opacity:0.78;font-weight:400;">${escapeHtml(exemplar)}:</span> ${escapeHtml(exactWordOverride)}`;
        titleText = `Bucket exemplar: ${cellVal} · Active word in this bucket: ${exactWordOverride}`;
      }
      html += `<td class="${cls}" title="${escapeHtml(titleText)}">${displayHtml}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody>";
  tableEl.innerHTML = html;
}

function initTraceWidget() {
  const sel = document.getElementById("line-selector");
  if (!sel || !FORENSIC_DATA || !FORENSIC_DATA.disassembly) return;
  currentTraceLines = FORENSIC_DATA.disassembly.sample_traces || {};
  const keys = Object.keys(currentTraceLines);
  if (keys.length === 0) return;

  sel.innerHTML = keys
    .map((k) => {
      const obj = currentTraceLines[k];
      const label = (obj && obj.friendly_label) || k;
      return `<option value="${escapeHtml(k)}">${escapeHtml(label)}</option>`;
    })
    .join("");

  sel.value = keys[0];
  selectTraceLine(keys[0]);
}

window.selectTraceLine = function (lineKey) {
  activeLineKey = lineKey;
  activeWordIdx = 0;
  const lineObj = currentTraceLines[lineKey] || {};
  activeChartMode = lineObj.chart_mode || (lineKey && lineKey.startsWith("f1r") ? "A" : "B");
  renderTraceState();
};

window.stepWord = function (delta) {
  const lineObj = currentTraceLines[activeLineKey] || {};
  const arr = lineObj.words || [];
  if (!arr.length) return;
  activeWordIdx = (activeWordIdx + delta + arr.length) % arr.length;
  renderTraceState();
};

window.pickTraceWord = function (idx) {
  stopAutoWalk();
  activeWordIdx = idx;
  renderTraceState();
};

window.stopAutoWalk = function () {
  if (autoWalkTimer) {
    clearInterval(autoWalkTimer);
    autoWalkTimer = null;
  }
  const btn = document.getElementById("autowalk-btn");
  if (btn) btn.textContent = "▶ Auto-Step Line";
};

window.toggleAutoWalk = function () {
  if (autoWalkTimer) {
    stopAutoWalk();
    return;
  }
  const btn = document.getElementById("autowalk-btn");
  if (btn) btn.textContent = "⏸ Pause";
  stepWord(1);
  autoWalkTimer = setInterval(() => {
    stepWord(1);
  }, 1150);
};

function renderTraceState() {
  const lineObj = currentTraceLines[activeLineKey] || {};
  const arr = lineObj.words || [];
  const ribbon = document.getElementById("word-ribbon");
  if (!ribbon || !arr.length) return;

  ribbon.innerHTML = arr
    .map(
      (item, idx) =>
        `<button type="button" class="word-chip ${idx === activeWordIdx ? "active" : ""}" onclick="pickTraceWord(${idx})">${idx + 1}. ${escapeHtml(item.word)}</button>`
    )
    .join("");

  const cur = arr[activeWordIdx];
  const prev = activeWordIdx > 0 ? arr[activeWordIdx - 1] : null;
  const curCoord = { r: cur.row_idx, c: cur.col_idx };
  const prevCoord = prev ? { r: prev.row_idx, c: prev.col_idx } : null;

  let opHeadline = OP_LABELS[cur.op] || cur.op;
  if (cur.op === "5_LOCAL_CHART_WALK_STEP") {
    if (cur.dist2d_from_prev === 0) {
      opHeadline = "Rule 5 · Exact Adjacent Repeat on Same Chart Square";
    } else if (cur.dist2d_from_prev !== null && cur.dist2d_from_prev <= 2) {
      opHeadline = "Rule 5 · Local 1–2 Square Step Across the 2D Chart";
    } else {
      opHeadline = "Rule 5 · Minimal 1–2 Letter/Glyph Spelling Edit";
    }
  } else if (cur.op === "7_FREE_ANCHOR_CELL_CHOICE" && cur.dist2d_from_prev === 0) {
    opHeadline = "Free Stem Choice · New Medial Stem Inside Same 2D Bucket";
  }
  document.getElementById("insp-op").textContent = opHeadline;
  document.getElementById("insp-word").innerHTML = `Word ${activeWordIdx + 1} of ${arr.length}: <span class="eva">${escapeHtml(cur.word)}</span>`;
  document.getElementById("insp-note").textContent = cur.note || "";
  document.getElementById("insp-coords").innerHTML =
    `Prefix: <strong>${escapeHtml(cur.prefix_disp)}</strong> &middot; Core: <strong>${escapeHtml(cur.core_disp)}</strong> &middot; End: <strong>${escapeHtml(cur.end_disp)}</strong><br/>` +
    `<span style="color:var(--ink-muted)">Chart Col: ${escapeHtml(cur.col_label)}</span>`;

  renderMasterGrid(activeChartMode, curCoord, prevCoord, cur.word);
}

window.switchWidgetTab = function (mode) {
  const realBtn = document.getElementById("tab-real-btn");
  const simBtn = document.getElementById("tab-sim-btn");
  const realPanel = document.getElementById("panel-real");
  const simPanel = document.getElementById("panel-sim");
  if (!realPanel || !simPanel) return;

  if (mode === "sim") {
    realBtn.classList.remove("active");
    simBtn.classList.add("active");
    realBtn.setAttribute("aria-selected", "false");
    simBtn.setAttribute("aria-selected", "true");
    realPanel.style.display = "none";
    simPanel.style.display = "block";
    if (simulatedParagraph.length === 0) generateSimulatedLine();
    else if (simulatedParagraph[0]) pickSimWord(0);
  } else {
    simBtn.classList.remove("active");
    realBtn.classList.add("active");
    simBtn.setAttribute("aria-selected", "false");
    realBtn.setAttribute("aria-selected", "true");
    simPanel.style.display = "none";
    realPanel.style.display = "block";
    const lineObj = currentTraceLines[activeLineKey] || {};
    activeChartMode = lineObj.chart_mode || (activeLineKey && activeLineKey.startsWith("f1r") ? "A" : "B");
    renderTraceState();
  }
};

/* Distinct empirical profiles & dedicated per-scribe empirical grids for Scribe 3 (B3), Scribe 2 (B2), and Scribe 1 (A1) */
const SCRIBE_PROFILES = {
  B3: {
    name: "Scribe 3 (Starred Recipes · Table B)",
    chart: "B3",
    chartFamily: "B",
    lineLengths: [8, 8, 7],
    carryProb: 0.34,
    walkProb: 0.32,
    variatioProb: 0.09,
    openerPrefixes: ["y", "d", "o", "s", "qo"],
    closerColHints: ["-am/-other", "-dy", "-y", "ch/sh+dy/y"],
  },
  B2: {
    name: "Scribe 2 (Bathhouse Pages · Table B)",
    chart: "B2",
    chartFamily: "B",
    lineLengths: [7, 7, 6],
    carryProb: 0.36,
    walkProb: 0.38,
    variatioProb: 0.11,
    openerPrefixes: ["d", "s", "o", "l", "qo"],
    closerColHints: ["-dy", "-y", "-edy/-eedy", "-ol"],
  },
  A1: {
    name: "Scribe 1 (Botanical Plant Pages · Table A)",
    chart: "A1",
    chartFamily: "A",
    lineLengths: [8, 7, 7],
    carryProb: 0.24,
    walkProb: 0.28,
    variatioProb: 0.08,
    openerPrefixes: ["s", "y", "d", "o", "qo"],
    closerColHints: ["-am/-an", "-y", "-dy", "-ol"],
  },
};

function toggleVariatioCandidates(word) {
  const out = [];
  if (word.includes("ee")) out.push(word.replace("ee", "e"));
  else if (word.includes("e")) out.push(word.replace("e", "ee"));
  if (word.includes("ii")) out.push(word.replace("ii", "i"));
  else if (word.includes("i")) out.push(word.replace("i", "ii"));
  return out;
}

window.generateSimulatedLine = function () {
  const scribeKey = (document.getElementById("sim-scribe") || {}).value || "B3";
  const profile = SCRIBE_PROFILES[scribeKey] || SCRIBE_PROFILES.B3;
  const isTopLine = (document.getElementById("sim-top-line") || {}).checked;
  activeChartMode = profile.chart;

  const chart = getActiveChartObj(profile.chart);
  if (!chart || !Array.isArray(chart.grid_16_by_16_preview)) return;

  const grid = chart.grid_16_by_16_preview;
  const rows = chart.row_axis_prefixes || [];
  const cols = chart.col_axis_top_core_endings || [];
  simulatedParagraph = [];

  function isAttestedInCell(word, r, c) {
    if (r < 0 || c < 0 || !grid[r]) return false;
    const topList = (grid[r].top_words && grid[r].top_words[c]) || [];
    return topList.some(([w]) => w === word);
  }

  function weightedPick(candidates) {
    if (!candidates.length) return { r: 4, c: 5, word: "chedy" };
    let totalW = 0;
    candidates.forEach((x) => {
      totalW += Math.sqrt(Math.max(1, x.weight || 1));
    });
    let roll = Math.random() * totalW;
    for (const c of candidates) {
      roll -= Math.sqrt(Math.max(1, c.weight || 1));
      if (roll <= 0) return c;
    }
    return candidates[candidates.length - 1];
  }

  function pickWordFromCell(r, c) {
    const topList = (grid[r].top_words && grid[r].top_words[c]) || [];
    if (topList.length > 0) {
      const cands = topList.map(([w, cnt]) => ({ r, c, word: w, weight: cnt }));
      return weightedPick(cands).word;
    }
    const raw = grid[r].cells[c] || "chedy";
    return raw.replace(/\(\d+\)$/, "");
  }

  function pickWeightedPool(allowedPrefixes, allowedCols, maxRadiusFrom) {
    const pool = [];
    for (let r = 0; r < grid.length; r++) {
      if (allowedPrefixes && !allowedPrefixes.includes(rows[r])) continue;
      for (let c = 0; c < cols.length; c++) {
        if (allowedCols && !allowedCols.includes(cols[c])) continue;
        const cnt = (grid[r].cell_counts && grid[r].cell_counts[c]) || 0;
        if (cnt <= 0) continue;
        if (maxRadiusFrom) {
          const dist = Math.abs(r - maxRadiusFrom.r) + Math.abs(c - maxRadiusFrom.c);
          if (dist === 0 || dist > maxRadiusFrom.radius) continue;
        }
        pool.push({ r, c, weight: cnt });
      }
    }
    if (!pool.length && maxRadiusFrom) return pickWeightedPool(allowedPrefixes, null, null);
    if (!pool.length) return pickWeightedPool(null, null, null);
    const cell = weightedPick(pool);
    return { r: cell.r, c: cell.c, word: pickWordFromCell(cell.r, cell.c) };
  }

  let prevLineLastWord = null;
  let prevLineEndedSh = false;

  for (let lineNum = 0; lineNum < 3; lineNum++) {
    const L = profile.lineLengths[lineNum];
    let prev = null; // MEMORY WIPED AT EVERY NEW LINE!
    const sameLineObjs = [];

    for (let i = 0; i < L; i++) {
      let chosen = null;
      let op = "";
      let note = "";

      if (i === 0 && lineNum === 0 && isTopLine) {
        chosen = pickWeightedPool(["p", "f"], null, null);
        op = OP_LABELS["1_PAR_TOP_LINE_PLUME"];
        note = `${profile.name}: Paragraph Line 1 opens with a tall p-/f- gallows plume.`;
      } else if (i === 0) {
        chosen = pickWeightedPool(profile.openerPrefixes, null, null);
        op = OP_LABELS["2_LINE_LEFT_MARGIN_OPENER"];
        if (lineNum > 0 && prevLineEndedSh && prevLineLastWord) {
          note = `New line after right-margin return: Line ${lineNum} ended on '${prevLineLastWord}' (sh-), and its qo- trigger resets across the margin.`;
        } else if (lineNum > 0 && prevLineLastWord) {
          note = `New line after right-margin return: fresh left-margin opener with zero word-to-word carry from Line ${lineNum}'s '${prevLineLastWord}'.`;
        } else {
          note = "Left-margin line opener picked fresh after right-margin return.";
        }
      } else if (i === L - 1 && lineNum === 0) {
        chosen = pickWeightedPool(["sh"], profile.closerColHints, null);
        op = OP_LABELS["6_RIGHT_MARGIN_CADENCE"];
        note = `Line 1 ends on '${chosen.word}' (sh-) at the right margin — Line 2 below drops that trigger and picks a fresh opener.`;
      } else if (i === L - 1) {
        const trueEndFilter = (w) => w.endsWith("am") || w.endsWith("dy") || w.endsWith("y") || w.endsWith("an") || w.endsWith("ol");
        chosen = pickWeightedPool(null, profile.closerColHints, null);
        if (!trueEndFilter(chosen.word)) {
          chosen = pickWeightedPool(["d", "ch", "o", "s"], ["-dy", "-y"], null);
        }
        op = OP_LABELS["6_RIGHT_MARGIN_CADENCE"];
        note = "Right edge of parchment reached: line closes with a margin cadence ending and wipes carry state.";
      } else if (prev && rows[prev.r] === "sh" && Math.random() < profile.carryProb) {
        chosen = pickWeightedPool(["qo"], null, null);
        op = OP_LABELS["3_CARRY_HOOK_SH_TO_QO"];
        note = `Inside the same line, '${prev.word}' (sh-) fired the qo- carry hook.`;
      } else if (sameLineObjs.length >= 1 && Math.random() < profile.variatioProb) {
        // Check earlier words on this same line (preferring earlier or previous word) and re-compute true (r, c) cell!
        const poolEarlier = [...sameLineObjs].reverse();
        for (const srcObj of poolEarlier) {
          for (const cand of toggleVariatioCandidates(srcObj.word)) {
            if (!cand || cand === srcObj.word || sameLineObjs.some((o) => o.word === cand)) continue;
            const newCoord = parseCleanThreePartsJS(cand, profile.chartFamily);
            if (newCoord.r >= 0 && newCoord.c >= 0 && isAttestedInCell(cand, newCoord.r, newCoord.c)) {
              chosen = { r: newCoord.r, c: newCoord.c, word: cand };
              op = OP_LABELS["4_SAMELINE_VARIATIO_TOGGLE"];
              note = `Same-line aesthetic variatio: toggled e↔ee / i↔ii on earlier '${srcObj.word}' → attested '${cand}' ([${rows[newCoord.r]}- | ${cols[newCoord.c]}]).`;
              break;
            }
          }
          if (chosen) break;
        }
      }

      if (!chosen) {
        if (prev && Math.random() < profile.walkProb) {
          chosen = pickWeightedPool(null, null, { r: prev.r, c: prev.c, radius: 2 });
          op = OP_LABELS["5_LOCAL_CHART_WALK_STEP"];
          note = `Local 1–2 square step across Table ${profile.chartFamily} from '${prev.word}'.`;
        } else {
          chosen = pickWeightedPool(["ch", "sh", "o", "qo", "d", "ok", "ot", "BARE"], null, null);
          op = OP_LABELS["7_FREE_ANCHOR_CELL_CHOICE"];
          note = `Free anchor jump (weighted by empirical ${profile.name} cell counts).`;
        }
      }

      sameLineObjs.push(chosen);
      simulatedParagraph.push({
        ...chosen,
        lineNum: lineNum + 1,
        wordInLine: i + 1,
        op,
        note,
        prevR: prev ? prev.r : -1,
        prevC: prev ? prev.c : -1,
      });
      prev = chosen;
    }

    if (sameLineObjs.length > 0) {
      prevLineLastWord = sameLineObjs[sameLineObjs.length - 1].word;
      prevLineEndedSh = prevLineLastWord.startsWith("sh");
    }
  }

  pickSimWord(0);
};

window.pickSimWord = function (idx) {
  const ribbon = document.getElementById("sim-ribbon");
  if (!ribbon || !simulatedParagraph.length) return;

  let html = "";
  for (let ln = 1; ln <= 3; ln++) {
    html += `<div class="sim-line-row"><span class="sim-line-tag">Line ${ln}</span>`;
    simulatedParagraph.forEach((w, globalIdx) => {
      if (w.lineNum !== ln) return;
      html += `<button type="button" class="word-chip ${globalIdx === idx ? "active" : ""}" onclick="pickSimWord(${globalIdx})">${escapeHtml(w.word)}</button>`;
    });
    html += `</div>`;
    if (ln < 3) {
      html += `<div class="sim-wrap-badge">&crarr; Right Margin Hit (End of Line ${ln}) &mdash; Word-to-Word Carry Memory Wiped to 0%</div>`;
    }
  }
  ribbon.innerHTML = html;

  const cur = simulatedParagraph[idx];
  const chart = getActiveChartObj(activeChartMode);
  const rows = (chart && chart.row_axis_prefixes) || [];
  const cols = (chart && chart.col_axis_top_core_endings) || [];

  document.getElementById("sim-op").textContent = cur.op;
  document.getElementById("sim-word").innerHTML = `Line ${cur.lineNum}, Word ${cur.wordInLine}: <span class="eva">${escapeHtml(cur.word)}</span>`;
  document.getElementById("sim-note").textContent = cur.note;
  document.getElementById("sim-coords").innerHTML =
    `Row: <strong>${escapeHtml(rows[cur.r] === "BARE" ? "(bare)" : rows[cur.r] + "-")}</strong><br/>` +
    `Col: <strong>${escapeHtml(cols[cur.c] || "")}</strong>`;

  const prevCoord = cur.prevR >= 0 ? { r: cur.prevR, c: cur.prevC } : null;
  renderMasterGrid(activeChartMode, { r: cur.r, c: cur.c }, prevCoord, cur.word);
};

function renderStrike14(s14) {
  const grid = document.getElementById("quire-timeline-grid");
  const hiBox = document.getElementById("strike14-highlights");
  const drawerMetrics = document.getElementById("strike14-expert-metrics");
  const expertsBox = document.getElementById("experts-strike14-container");

  const quireCards =
    s14 && Array.isArray(s14.quire_cards) && s14.quire_cards.length > 0 ? s14.quire_cards : DEFAULT_QUIRES;

  if (grid) {
    grid.innerHTML = quireCards
      .map(
        (q, i) => `
      <div class="quire-card">
        <div class="quire-step-num">Workshop Unit ${i + 1} &middot; ${escapeHtml(q.chart)}</div>
        <h4>${escapeHtml(q.quire)} <small style="font-weight:400; color:var(--ink-muted);">(${escapeHtml(q.bound)})</small></h4>
        <p class="quire-meta"><strong>${escapeHtml(q.hands)}:</strong> ${escapeHtml(q.note)}</p>
      </div>`
      )
      .join("");
  }

  if (s14 && Object.keys(s14).length > 0) {
    const summaryLine = s14.plain_english_headline || "";
    if (hiBox && summaryLine) {
      hiBox.innerHTML = `<div class="callout" style="margin:0;"><strong>Out-of-Sample Page-Order Summary:</strong> ${escapeHtml(summaryLine)}</div>`;
    }
    if (drawerMetrics && s14.key_metrics_table) {
      drawerMetrics.innerHTML = renderKeyMetricsTable(s14.key_metrics_table);
    }
    if (expertsBox) {
      expertsBox.innerHTML = renderFullStrike14ExpertPanel(s14);
    }
  }
}

function renderKeyMetricsTable(rows) {
  if (!Array.isArray(rows) || !rows.length) return "";
  return `<div class="table-scroll"><table class="data-table">
    <thead><tr><th>Test / Stratum</th><th>Observed</th><th>Null / Bound Baseline</th><th>Statistic</th></tr></thead>
    <tbody>${rows
      .map(
        (r) =>
          `<tr><td><strong>${escapeHtml(r.label)}</strong></td><td><code>${escapeHtml(r.observed)}</code></td><td><code>${escapeHtml(r.baseline)}</code></td><td><code>${escapeHtml(r.stat)}</code></td></tr>`
      )
      .join("")}</tbody>
  </table></div>`;
}

function renderFullStrike14ExpertPanel(s14) {
  let html = `<h3 style="margin-bottom:0.5rem;">Reconstructed Production Phases &amp; Directional Anchoring</h3>`;
  if (Array.isArray(s14.reconstructed_production_phases)) {
    html += `<ul>`;
    s14.reconstructed_production_phases.forEach((p) => {
      html += `<li style="margin-bottom:0.5rem;"><strong>${escapeHtml(p.phase)}:</strong> ${escapeHtml(p.details)}</li>`;
    });
    html += `</ul>`;
  }
  html += `<p style="font-size:0.86rem; color:var(--ink-muted); margin-bottom:0;"><strong>Note on 1D Seriation Directionality:</strong> Because cosine step-similarity paths are symmetric under global reversal, temporal orientation is anchored externally by (a) the physical Botanical &rarr; Pharmaceutical format transition across Quires 1&ndash;7 &rarr; 15/19 and (b) the shared Quire 8[H] bridge sheets (<code>f57+f66</code> and <code>f58+f65</code>) linking late <code>Table A</code> to early <code>Table B</code>.</p>`;
  return html;
}

/* Universal Click-to-Zoom Lightbox for Every Manuscript Scan */
function initLightbox() {
  let modal = document.getElementById("scan-lightbox");
  if (!modal) {
    modal = document.createElement("div");
    modal.id = "scan-lightbox";
    modal.className = "lightbox-backdrop";
    modal.innerHTML = `
      <div class="lightbox-inner" onclick="event.stopPropagation()">
        <button type="button" class="lightbox-close" onclick="closeLightbox()">Close &times;</button>
        <img id="lightbox-img" src="" alt="Full-resolution manuscript scan" />
        <div id="lightbox-cap" class="lightbox-caption"></div>
      </div>`;
    modal.addEventListener("click", closeLightbox);
    document.body.appendChild(modal);
  }

  document.querySelectorAll(".ms-frame img, .scan-card-img img, .evidence-media img, .zoomable-scan").forEach((img) => {
    if (img.closest("a.smoking-card-link")) return;
    img.addEventListener("click", () => {
      const fullSrc = img.getAttribute("data-fullsrc") || img.getAttribute("src");
      document.getElementById("lightbox-img").src = fullSrc;
      document.getElementById("lightbox-cap").textContent = img.getAttribute("alt") || "";
      modal.classList.add("open");
    });
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLightbox();
  });
}

window.closeLightbox = function () {
  const modal = document.getElementById("scan-lightbox");
  if (modal) modal.classList.remove("open");
};

async function boot() {
  initLightbox();
  renderStrike14(null);
  try {
    const res = await fetch("./data/forensic_data.json");
    if (!res.ok) return;
    FORENSIC_DATA = await res.json();
    renderCipherBars(FORENSIC_DATA.cipher_benchmarks);
    renderLineWrapBars(FORENSIC_DATA.line_wrap_smoking_gun);
    initTraceWidget();
    renderStrike14(FORENSIC_DATA.strike14_page_order);
  } catch (err) {
    console.error("Failed to load forensic_data.json:", err);
  }
}

document.addEventListener("DOMContentLoaded", boot);
