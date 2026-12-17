#!/usr/bin/env python3
"""Build self-contained explorer.html embedding data.json for all 491 Volt Europa policies."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = json.loads((BASE / "data.json").read_text(encoding="utf-8"))
VAL_DEFS = {
    "VAL-1": {
        "definition": "Volt supports institutions that give more decision-making power to the European people. This implies both ensuring that citizens’ representatives hold the bulk of the power and that these representatives have incentives to represent the general interests of their constituency.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 6",
    },
    "VAL-2": {
        "definition": "Volt supports increased competencies at the European level only if that is the level at which they are best handled. All matters should be handled by the most appropriate level of government.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 7",
    },
    "VAL-3": {
        "definition": "Volt supports the establishment of institutions that can act effectively, we must avoid the creation and continuation of institutions that are gridlocked by the need for consensus.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 7",
    },
    "VAL-4": {
        "definition": "Volt supports popular involvement in political decision-making and believes that the people need to have access to what their representatives discuss and decide.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 7",
    },
    "VAL-5": {
        "definition": "Unlike the current institutional set-up, Volt supports institutions and procedures that citizens can understand and make their own.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 7",
    },
    "VAL-6": {
        "definition": "Volt supports a system which is, from elections to popular contributions, designed to simplify and encourage citizens’ involvement.",
        "source_ref": "MoP 9.0 CH-5+1 (EU Reform), p. 7",
    },
}
for v in DATA.get("values", []):
    if v["id"] in VAL_DEFS:
        v.update(VAL_DEFS[v["id"]])
RAW_YAML = {
    m["file"]: (BASE / "output" / m["file"]).read_text(encoding="utf-8")
    for m in DATA["modules"]
    if (BASE / "output" / m["file"]).exists()
}

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Volt Europa Formal Policy Explorer (Full Corpus)</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 antialiased m-0 p-4 sm:p-6">
  <div class="max-w-7xl mx-auto space-y-4 min-w-0">

    <!-- Header -->
    <header class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pb-3 border-b border-slate-800">
      <div>
        <div class="flex items-center gap-2 flex-wrap">
          <h1 class="text-lg font-semibold tracking-tight text-white">Volt Europa — Full Formal Policy Explorer</h1>
          <span id="corpus-badge" class="text-xs px-2 py-0.5 rounded-full bg-indigo-950 text-indigo-300 border border-indigo-800 font-medium"></span>
        </div>
        <p class="text-xs text-slate-400 mt-0.5">
          All 15 published PDFs (488 pages) mapped to Goals, Causal Hypotheses, Policies, Tensions &amp; Contested Contradictions.
        </p>
      </div>

      <nav class="flex items-center gap-1.5 overflow-x-auto whitespace-nowrap pb-1 sm:pb-0">
        <button data-tab="values" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Values &amp; Goals</button>
        <button data-tab="hypotheses" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Hypotheses</button>
        <button data-tab="policies" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Policies</button>
        <button data-tab="tensions" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Hotspots &amp; Tensions</button>
        <button data-tab="modules" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Modules</button>
        <button data-tab="yaml" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Raw YAML</button>
      </nav>
    </header>

    <!-- Search & Filters -->
    <section class="bg-slate-900 border border-slate-800 rounded-lg p-3 flex flex-col md:flex-row gap-2.5 items-stretch md:items-center justify-between">
      <div class="flex flex-wrap items-center gap-2 flex-1">
        <input id="search-input" type="text" placeholder="Search ID, title, action, or source_ref..."
          class="text-xs px-3 py-1.5 rounded-md bg-slate-950 border border-slate-700 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 w-full sm:w-64" />
        <select id="module-filter" class="text-xs px-2.5 py-1.5 rounded-md bg-slate-950 border border-slate-700 text-slate-100">
          <option value="">All 14 Modules</option>
        </select>
        <select id="flag-filter" class="text-xs px-2.5 py-1.5 rounded-md bg-slate-950 border border-slate-700 text-slate-100">
          <option value="">All Policies</option>
          <option value="tensions">Has Declared Tensions (63)</option>
          <option value="contested">Has Contested Contradictions (27)</option>
          <option value="xrefs">Has Cross-Refs</option>
          <option value="inferred_hyp">Uses Inferred Hypothesis</option>
        </select>
      </div>
      <div class="flex items-center gap-2 text-xs text-slate-400">
        <span id="match-count"></span>
        <button id="reset-sim-btn" onclick="resetFalsifications()" class="hidden px-2 py-1 rounded border border-rose-700 text-rose-300 hover:bg-rose-950 cursor-pointer">
          Reset Falsified (<span id="falsified-cnt">0</span>)
        </button>
      </div>
    </section>

    <!-- Main Layout -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">

      <!-- Left Pane -->
      <main class="lg:col-span-8 bg-slate-900 border border-slate-800 rounded-lg p-4 min-w-0">

        <!-- TAB 1: POLICIES -->
        <div id="view-policies" class="space-y-2 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 2: VALUES & GOALS -->
        <div id="view-values" class="hidden space-y-4 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 3: HYPOTHESES -->
        <div id="view-hypotheses" class="hidden space-y-4 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 3: HOTSPOTS & TENSIONS -->
        <div id="view-tensions" class="hidden space-y-4 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 4: MODULES -->
        <div id="view-modules" class="hidden grid grid-cols-1 sm:grid-cols-2 gap-3"></div>

        <!-- TAB 5: RAW YAML -->
        <div id="view-yaml" class="hidden space-y-3">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-800">
            <select id="yaml-file-select" class="text-xs px-2.5 py-1.5 rounded-md bg-slate-950 border border-slate-700 text-slate-100 max-w-full"></select>
            <div class="flex items-center gap-1.5 flex-wrap">
              <div class="flex items-center gap-1">
                <input id="yaml-search" type="text" placeholder="Find in YAML..."
                  class="text-xs px-2.5 py-1 rounded-md bg-slate-950 border border-slate-700 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 w-36 sm:w-44" />
                <span id="yaml-match-count" class="text-[11px] text-slate-400 px-1 min-w-[3.5rem] text-center"></span>
                <button onclick="stepYamlMatch(-1)" title="Previous match" class="text-xs px-1.5 py-1 rounded border border-slate-700 bg-slate-950 text-slate-300 hover:border-indigo-500 cursor-pointer">▲</button>
                <button onclick="stepYamlMatch(1)" title="Next match" class="text-xs px-1.5 py-1 rounded border border-slate-700 bg-slate-950 text-slate-300 hover:border-indigo-500 cursor-pointer">▼</button>
              </div>
              <button id="yaml-copy-btn" onclick="copyYaml()" class="text-xs px-2.5 py-1 rounded border border-slate-700 bg-slate-950 text-slate-200 hover:border-indigo-500 cursor-pointer">Copy</button>
              <button onclick="downloadYaml()" class="text-xs px-2.5 py-1 rounded border border-slate-700 bg-slate-950 text-slate-200 hover:border-indigo-500 cursor-pointer">Download</button>
            </div>
          </div>
          <div id="yaml-meta" class="text-[11px] text-slate-400 flex items-center justify-between"></div>
          <div id="yaml-viewer" class="max-h-[64vh] overflow-auto rounded-md border border-slate-800 bg-slate-950 font-mono text-xs leading-5"></div>
        </div>

      </main>

      <!-- Right Inspector -->
      <aside class="lg:col-span-4 bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3 min-w-0 sticky top-4">
        <div id="inspector" class="space-y-3 text-xs"></div>
      </aside>

    </div>
  </div>

  <script>
    const DATA = __DATA_JSON__;
    const RAW_YAML = __RAW_YAML_JSON__;
    const GOALS = Object.fromEntries(DATA.goals.map(g => [g.id, g]));
    const HYPS = Object.fromEntries(DATA.hypotheses.map(h => [h.id, h]));
    const POLS = Object.fromEntries(DATA.policies.map(p => [p.id, p]));
    const VALS = Object.fromEntries(DATA.values.map(v => [v.id, v]));
    const MOD_BY_ID = Object.fromEntries(DATA.modules.map(m => [m.id, m]));

    let activeTab = "values";
    let selected = { kind: "value", id: DATA.values[0]?.id || "VAL-1" };
    const falsifiedHyps = new Set();
    let yamlMatches = [];
    let yamlMatchIdx = -1;
    let yamlHighlightLine = -1;

    function esc(s) {
      return String(s ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
    }

    function isPolicyImpacted(p) {
      return (p.implements || []).some(hid => falsifiedHyps.has(hid));
    }

    function initFilters() {
      const modSel = document.getElementById("module-filter");
      const yamlSel = document.getElementById("yaml-file-select");
      DATA.modules.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m.id;
        opt.textContent = `${m.id}: ${m.name} (${m.pol_count})`;
        modSel.appendChild(opt);

        const yopt = document.createElement("option");
        yopt.value = m.file;
        yopt.textContent = `${m.id}: ${m.name} — output/${m.file}`;
        yamlSel.appendChild(yopt);
      });
      document.getElementById("corpus-badge").textContent =
        `${DATA.policies.length} Policies · ${DATA.goals.length} Goals · ${DATA.hypotheses.length} Hypotheses`;
    }

    function getFilteredPolicies() {
      const q = document.getElementById("search-input").value.trim().toLowerCase();
      const mod = document.getElementById("module-filter").value;
      const flag = document.getElementById("flag-filter").value;

      return DATA.policies.filter(p => {
        if (mod && p.module_id !== mod) return false;
        if (flag === "tensions" && !(p.tensions && p.tensions.length)) return false;
        if (flag === "contested" && !(p.contested_contradictions && p.contested_contradictions.length)) return false;
        if (flag === "xrefs" && !(p.cross_refs && p.cross_refs.length)) return false;
        if (flag === "inferred_hyp") {
          const hasInf = (p.implements || []).some(hid => HYPS[hid]?.status === "inferred");
          if (!hasInf) return false;
        }
        if (q) {
          const hay = `${p.id} ${p.title} ${p.action} ${p.source_ref} ${p.module_id}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    function renderPolicies() {
      const list = getFilteredPolicies();
      document.getElementById("match-count").textContent = `${list.length} / ${DATA.policies.length} policies`;
      const el = document.getElementById("view-policies");
      if (!list.length) {
        el.innerHTML = `<div class="text-xs text-slate-400 py-8 text-center">No matching policies found.</div>`;
        return;
      }
      el.innerHTML = list.map(p => {
        const isSel = selected.kind === "policy" && selected.id === p.id;
        const impacted = isPolicyImpacted(p);
        const tCnt = (p.tensions || []).length;
        const cCnt = (p.contested_contradictions || []).length;
        const xCnt = (p.cross_refs || []).length;
        return `
          <div onclick="selectItem('policy','${p.id}')"
            class="p-3 rounded-md border cursor-pointer transition-colors ${
              impacted ? "border-rose-600 bg-rose-950/20" :
              isSel ? "border-indigo-500 bg-slate-800" : "border-slate-800 bg-slate-950 hover:border-slate-600"
            }">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <div class="flex items-center gap-2 flex-wrap">
                  <span class="text-xs font-mono font-bold text-indigo-400">${esc(p.id)}</span>
                  <span class="text-xs text-slate-400">${esc(p.module_id)}</span>
                  ${impacted ? `<span class="text-xs px-1.5 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-700">⚠ Hypothesis Falsified</span>` : ""}
                </div>
                <div class="text-xs font-semibold text-slate-100 mt-1">${esc(p.title)}</div>
                <div class="text-xs text-slate-400 mt-0.5 line-clamp-2">${esc(p.action)}</div>
              </div>
              <div class="flex flex-col items-end gap-1 shrink-0 text-xs">
                <span class="text-slate-500">${esc(p.source_ref)}</span>
                <div class="flex gap-1 flex-wrap justify-end">
                  ${tCnt ? `<span class="px-1.5 py-0.5 rounded border border-amber-700 text-amber-300">${tCnt} tension</span>` : ""}
                  ${cCnt ? `<span class="px-1.5 py-0.5 rounded border border-rose-700 text-rose-300">${cCnt} contested</span>` : ""}
                  ${xCnt ? `<span class="px-1.5 py-0.5 rounded border border-sky-800 text-sky-300">${xCnt} xref</span>` : ""}
                </div>
              </div>
            </div>
          </div>
        `;
      }).join("");
    }

    function renderValuesAndGoals() {
      const q = document.getElementById("search-input").value.trim().toLowerCase();
      const mod = document.getElementById("module-filter").value;
      const valStats = {};
      DATA.values.forEach(v => valStats[v.id] = { goals: 0, help: 0, hurt: 0 });
      DATA.goals.forEach(g => (g.serves || []).forEach(vid => { if (valStats[vid]) valStats[vid].goals++; }));
      DATA.hypotheses.forEach(h => (h.effects || []).forEach(e => {
        if (valStats[e.target]) {
          if (e.direction === "+help") valStats[e.target].help++;
          if (e.direction === "-hurt") valStats[e.target].hurt++;
        }
      }));

      const goals = DATA.goals.filter(g => {
        if (mod && g.module_id !== mod) return false;
        if (q && !`${g.id} ${g.title} ${g.description} ${g.module_id}`.toLowerCase().includes(q)) return false;
        return true;
      });

      const el = document.getElementById("view-values");
      el.innerHTML = `
        <div class="space-y-2">
          <div>
            <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400">Guiding Principles / Axioms (${DATA.values.length})</h2>
            <p class="text-[11px] text-slate-500 mt-0.5">Volt's 6 foundational principles from the schema. Goals serve these principles, and hypotheses predict +help / -hurt effects on them.</p>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            ${DATA.values.map(v => {
              const s = valStats[v.id];
              const isSel = selected.kind === "value" && selected.id === v.id;
              return `
                <div onclick="selectItem('value','${v.id}')" class="p-3 rounded-md border cursor-pointer transition-colors ${
                  isSel ? "border-violet-500 bg-slate-800" : "border-slate-800 bg-slate-950 hover:border-violet-500"
                }">
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-xs font-mono font-bold text-violet-400">${esc(v.id)}</span>
                    <span class="text-[11px] text-slate-400">${s.goals} goals</span>
                  </div>
                  <div class="text-xs font-semibold text-white mt-1">${esc(v.name)}</div>
                  ${v.definition ? `<p class="text-[11px] text-slate-400 mt-1 line-clamp-3">${esc(v.definition)}</p>` : ""}
                  <div class="flex gap-2 text-[11px] mt-1.5">
                    <span class="text-emerald-400">+help: ${s.help}</span>
                    <span class="text-rose-400">-hurt: ${s.hurt}</span>
                  </div>
                </div>
              `;
            }).join("")}
          </div>
        </div>
        <div class="space-y-2 pt-2">
          <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400">Goals (${goals.length})</h2>
          ${goals.length ? goals.map(g => {
            const isSel = selected.kind === "goal" && selected.id === g.id;
            return `
              <div onclick="selectItem('goal','${g.id}')" class="p-3 rounded-md border cursor-pointer transition-colors ${
                isSel ? "border-sky-500 bg-slate-800" : "border-slate-800 bg-slate-950 hover:border-slate-600"
              }">
                <div class="flex items-center justify-between gap-2">
                  <div class="flex items-center gap-2 flex-wrap">
                    <span class="text-xs font-mono font-bold text-sky-400">${esc(g.id)}</span>
                    <span class="text-xs text-slate-400">${esc(g.module_id)}</span>
                  </div>
                  <span class="text-xs text-slate-500">${esc(g.source_ref)}</span>
                </div>
                <div class="text-xs font-semibold text-slate-100 mt-1">${esc(g.title)}</div>
                <p class="text-xs text-slate-400 mt-0.5 line-clamp-2">${esc(g.description)}</p>
                ${(g.serves || []).length ? `<div class="flex flex-wrap gap-1 mt-1.5">${g.serves.map(vid => `<span class="text-[11px] px-1.5 py-0.5 rounded border border-violet-800 text-violet-300">${esc(vid)}</span>`).join("")}</div>` : ""}
              </div>
            `;
          }).join("") : `<div class="text-xs text-slate-400 py-6 text-center">No matching goals found.</div>`}
        </div>
      `;
    }

    function renderHypotheses() {
      const q = document.getElementById("search-input").value.trim().toLowerCase();
      const mod = document.getElementById("module-filter").value;
      const hyps = DATA.hypotheses.filter(h => {
        if (mod && h.module_id !== mod) return false;
        if (q && !`${h.id} ${h.claim} ${h.module_id}`.toLowerCase().includes(q)) return false;
        return true;
      });
      const el = document.getElementById("view-hypotheses");
      el.innerHTML = `
        <div class="space-y-2">
          <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400">Causal Hypotheses (${hyps.length})</h2>
          ${hyps.map(h => {
            const falsified = falsifiedHyps.has(h.id);
            const isSel = selected.kind === "hyp" && selected.id === h.id;
            return `
              <div onclick="selectItem('hyp','${h.id}')"
                class="p-3 rounded-md border cursor-pointer ${
                  falsified ? "border-rose-600 bg-rose-950/20" :
                  isSel ? "border-indigo-500 bg-slate-800" : "border-slate-800 bg-slate-950 hover:border-slate-600"
                }">
                <div class="flex items-center justify-between gap-2">
                  <div class="flex items-center gap-2">
                    <span class="text-xs font-mono font-bold text-emerald-400">${esc(h.id)}</span>
                    <span class="text-xs px-1.5 py-0.5 rounded border ${
                      h.status === "inferred" ? "border-amber-700 text-amber-300" : "border-slate-700 text-slate-300"
                    }">${esc(h.status)}</span>
                    ${falsified ? `<span class="text-xs text-rose-400 font-semibold">FALSIFIED</span>` : ""}
                  </div>
                  <span class="text-xs text-slate-500">${esc(h.source_ref)}</span>
                </div>
                <p class="text-xs text-slate-200 mt-1.5">${esc(h.claim)}</p>
              </div>
            `;
          }).join("")}
        </div>
      `;
    }

    function renderTensions() {
      const el = document.getElementById("view-tensions");
      const valCounts = {};
      DATA.values.forEach(v => valCounts[v.id] = { serves: 0, help: 0, hurt: 0, tensions: 0 });
      DATA.goals.forEach(g => (g.serves || []).forEach(v => { if (valCounts[v]) valCounts[v].serves++; }));
      DATA.hypotheses.forEach(h => (h.effects || []).forEach(e => {
        if (valCounts[e.target]) {
          if (e.direction === "+help") valCounts[e.target].help++;
          if (e.direction === "-hurt") valCounts[e.target].hurt++;
        }
      }));
      DATA.policies.forEach(p => (p.tensions || []).forEach(t => {
        const tgt = String(t.target || "");
        DATA.values.forEach(v => {
          if (tgt.includes(v.id) || tgt.toLowerCase().includes(v.name.toLowerCase())) valCounts[v.id].tensions++;
        });
      }));

      const tensionPols = DATA.policies.filter(p => (p.tensions && p.tensions.length) || (p.contested_contradictions && p.contested_contradictions.length));

      el.innerHTML = `
        <div class="space-y-3">
          <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400">Guiding Principle Hotspots</h2>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            ${DATA.values.map(v => {
              const c = valCounts[v.id];
              return `
                <div class="p-3 rounded-md border border-slate-800 bg-slate-950 space-y-1.5">
                  <div class="flex items-center justify-between text-xs">
                    <span class="font-semibold text-white">${v.id}: ${esc(v.name)}</span>
                    <span class="text-slate-400">${c.serves} goals</span>
                  </div>
                  <div class="flex gap-2 text-xs">
                    <span class="text-emerald-400">+help: ${c.help}</span>
                    <span class="text-rose-400">-hurt: ${c.hurt}</span>
                    <span class="text-amber-300">tensions: ${c.tensions}</span>
                  </div>
                </div>
              `;
            }).join("")}
          </div>

          <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-400 pt-2">Policies with Tensions or Contested Contradictions (${tensionPols.length})</h2>
          <div class="space-y-2">
            ${tensionPols.map(p => `
              <div onclick="selectItem('policy','${p.id}')" class="p-2.5 rounded-md border border-slate-800 bg-slate-950 hover:border-amber-600 cursor-pointer">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-mono font-bold text-indigo-400">${esc(p.id)} · ${esc(p.title)}</span>
                  <span class="text-slate-500">${esc(p.module_id)}</span>
                </div>
                ${(p.tensions || []).map(t => `<div class="text-xs text-amber-300 mt-1">Tension vs ${esc(t.target)} (${esc(t.severity)}): ${esc(t.resolution)}</div>`).join("")}
                ${(p.contested_contradictions || []).map(c => `<div class="text-xs text-rose-300 mt-1">Contested (${esc(c.claimed_conflict)}): ${esc(c.response)}</div>`).join("")}
              </div>
            `).join("")}
          </div>
        </div>
      `;
    }

    function renderModules() {
      const el = document.getElementById("view-modules");
      el.innerHTML = DATA.modules.map(m => `
        <div onclick="filterByModule('${m.id}')" class="p-3 rounded-md border border-slate-800 bg-slate-950 hover:border-indigo-500 cursor-pointer space-y-1.5">
          <div class="flex items-center justify-between gap-2">
            <span class="text-xs font-mono font-bold text-indigo-400">${esc(m.id)}</span>
            <span class="text-xs px-1.5 py-0.5 rounded border ${
              m.mutable_by_chapters ? "border-emerald-800 text-emerald-300" : "border-amber-800 text-amber-300"
            }">${m.mutable_by_chapters ? "Chapter-Adaptable" : "Immutable"}</span>
          </div>
          <div class="text-xs font-semibold text-white">${esc(m.name)}</div>
          <div class="flex items-center justify-between gap-2 pt-0.5">
            <span class="text-xs text-slate-400">${m.goal_count} Goals · ${m.hyp_count} Hypotheses · ${m.pol_count} Policies</span>
            <button onclick="event.stopPropagation(); openYamlForModule('${m.id}')" class="text-[11px] px-2 py-0.5 rounded border border-slate-700 text-slate-300 hover:border-indigo-500 hover:text-white cursor-pointer shrink-0">View YAML</button>
          </div>
        </div>
      `).join("");
    }

    function renderInspector() {
      const el = document.getElementById("inspector");
      if (selected.kind === "policy") {
        const p = POLS[selected.id];
        if (!p) return;
        const impacted = isPolicyImpacted(p);
        el.innerHTML = `
          <div class="pb-2 border-b border-slate-800">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-indigo-400">${esc(p.id)}</span>
              <div class="flex items-center gap-2">
                <span class="text-slate-400">${esc(p.source_ref)}</span>
                <button onclick="openYamlForItem('${p.module_id}','${p.id}')" class="px-1.5 py-0.5 rounded border border-slate-700 text-slate-300 hover:border-indigo-500 hover:text-white cursor-pointer">YAML</button>
              </div>
            </div>
            <h2 class="text-sm font-semibold text-white mt-1">${esc(p.title)}</h2>
            <div class="text-slate-400 mt-0.5">${esc(p.module_id)} · ${esc(p.module_name)}</div>
          </div>
          ${impacted ? `<div class="p-2 rounded border border-rose-700 bg-rose-950/40 text-rose-300"><strong>Dependency Alert:</strong> Underlying hypothesis marked falsified.</div>` : ""}
          <p class="text-slate-200 leading-relaxed">${esc(p.action)}</p>
          ${(p.implements || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Implements Hypotheses</div>
              ${p.implements.map(hid => {
                const h = HYPS[hid];
                return `<button onclick="selectItem('hyp','${hid}')" class="block w-full text-left p-2 rounded border border-slate-800 bg-slate-950 hover:border-emerald-500 cursor-pointer">
                  <span class="font-mono font-bold text-emerald-400">${esc(hid)}</span>
                  <div class="text-slate-300 mt-0.5">${esc(h?.claim || "")}</div>
                </button>`;
              }).join("")}
            </div>` : ""}
          ${(p.targets || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Direct Goals</div>
              ${p.targets.map(gid => {
                const g = GOALS[gid];
                return `<button onclick="selectItem('goal','${gid}')" class="block w-full text-left p-2 rounded border border-slate-800 bg-slate-950 hover:border-sky-500 cursor-pointer">
                  <span class="font-mono font-bold text-sky-400">${esc(gid)}</span>: ${esc(g?.title || "")}
                </button>`;
              }).join("")}
            </div>` : ""}
          ${(p.tensions || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Declared Tensions</div>
              ${p.tensions.map(t => `<div class="p-2 rounded border border-amber-900 bg-amber-950/20 space-y-0.5">
                <div class="font-semibold text-amber-300">vs ${esc(t.target)} (${esc(t.severity)} · ${esc(t.status || "inferred")})</div>
                <div class="text-slate-300">${esc(t.resolution)}</div>
              </div>`).join("")}
            </div>` : ""}
          ${(p.contested_contradictions || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Contested Contradictions</div>
              ${p.contested_contradictions.map(c => `<div class="p-2 rounded border border-rose-900 bg-rose-950/20 space-y-1">
                <div class="font-semibold text-rose-300">${esc(c.claimed_conflict)}</div>
                <div class="text-slate-400"><strong>Critique:</strong> ${esc(c.argument)}</div>
                <div class="text-slate-200"><strong>Response (${esc(c.response_type)}):</strong> ${esc(c.response)}</div>
              </div>`).join("")}
            </div>` : ""}
          ${(p.cross_refs || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Cross-References</div>
              <div class="flex flex-wrap gap-1">
                ${p.cross_refs.map(x => `<span class="px-2 py-0.5 rounded bg-slate-950 border border-slate-700 text-sky-300">${esc(x)}</span>`).join("")}
              </div>
            </div>` : ""}
        `;
      } else if (selected.kind === "hyp") {
        const h = HYPS[selected.id];
        if (!h) return;
        const falsified = falsifiedHyps.has(h.id);
        const linkedPols = DATA.policies.filter(p => (p.implements || []).includes(h.id));
        el.innerHTML = `
          <div class="pb-2 border-b border-slate-800">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-emerald-400">${esc(h.id)}</span>
              <div class="flex items-center gap-2">
                <span class="text-slate-400">${esc(h.source_ref)}</span>
                <button onclick="openYamlForItem('${h.module_id}','${h.id}')" class="px-1.5 py-0.5 rounded border border-slate-700 text-slate-300 hover:border-indigo-500 hover:text-white cursor-pointer">YAML</button>
              </div>
            </div>
            <div class="text-slate-400 mt-0.5">${esc(h.module_id)} · status: ${esc(h.status)}</div>
          </div>
          <p class="text-slate-100 leading-relaxed">${esc(h.claim)}</p>
          <button onclick="toggleFalsify('${h.id}')" class="w-full py-1.5 px-3 rounded border font-medium cursor-pointer ${
            falsified ? "bg-rose-700 border-rose-500 text-white" : "border-slate-700 text-slate-200 hover:border-rose-500"
          }">${falsified ? "Falsified (Click to Restore)" : "Simulate Falsification"}</button>
          ${(h.assumptions || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Assumptions</div>
              <ul class="list-disc pl-4 text-slate-300 space-y-0.5">${h.assumptions.map(a => `<li>${esc(a)}</li>`).join("")}</ul>
            </div>` : ""}
          ${(h.effects || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Predicted Effects</div>
              ${h.effects.map(e => {
                const tgtKind = VALS[e.target] ? "value" : GOALS[e.target] ? "goal" : null;
                const tgtEl = tgtKind
                  ? `<button onclick="selectItem('${tgtKind}','${e.target}')" class="font-mono text-sky-400 hover:underline cursor-pointer">${esc(e.target)}</button>`
                  : `<span class="font-mono text-sky-400">${esc(e.target)}</span>`;
                return `<div class="p-2 rounded border border-slate-800 bg-slate-950 space-y-0.5">
                  <div class="flex justify-between">${tgtEl}<span class="${e.direction==="+help"?"text-emerald-400":"text-rose-400"}">${esc(e.direction)}</span></div>
                  ${e.falsified_if ? `<div class="text-slate-400"><strong>Falsified if:</strong> ${esc(e.falsified_if)}</div>` : ""}
                </div>`;
              }).join("")}
            </div>` : ""}
          <div class="space-y-1">
            <div class="font-semibold uppercase tracking-wider text-slate-400">Dependent Policies (${linkedPols.length})</div>
            ${linkedPols.map(p => `<button onclick="selectItem('policy','${p.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-indigo-500 cursor-pointer">
              <span class="font-mono text-indigo-400">${esc(p.id)}</span> ${esc(p.title)}
            </button>`).join("")}
          </div>
        `;
      } else if (selected.kind === "goal") {
        const g = GOALS[selected.id];
        if (!g) return;
        const linkedHyps = DATA.hypotheses.filter(h => (h.effects || []).some(e => e.target === g.id));
        const directPols = DATA.policies.filter(p => (p.targets || []).includes(g.id));
        el.innerHTML = `
          <div class="pb-2 border-b border-slate-800">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-sky-400">${esc(g.id)}</span>
              <div class="flex items-center gap-2">
                <span class="text-slate-400">${esc(g.source_ref)}</span>
                <button onclick="openYamlForItem('${g.module_id}','${g.id}')" class="px-1.5 py-0.5 rounded border border-slate-700 text-slate-300 hover:border-indigo-500 hover:text-white cursor-pointer">YAML</button>
              </div>
            </div>
            <h2 class="text-sm font-semibold text-white mt-1">${esc(g.title)}</h2>
            <div class="text-slate-400 mt-0.5">${esc(g.module_id)} · ${esc(g.module_name)}</div>
          </div>
          <p class="text-slate-200 leading-relaxed">${esc(g.description)}</p>
          ${(g.serves || []).length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Serves Guiding Principles</div>
              <div class="flex flex-wrap gap-1.5">
                ${g.serves.map(vid => {
                  const v = VALS[vid];
                  return `<button onclick="selectItem('value','${vid}')" class="px-2 py-1 rounded border border-violet-800 bg-violet-950/30 text-violet-300 hover:border-violet-500 cursor-pointer">${esc(vid)}: ${esc(v?.name || "")}</button>`;
                }).join("")}
              </div>
            </div>` : ""}
          ${linkedHyps.length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Hypotheses Targeting Goal (${linkedHyps.length})</div>
              ${linkedHyps.map(h => `<button onclick="selectItem('hyp','${h.id}')" class="block w-full text-left p-2 rounded border border-slate-800 bg-slate-950 hover:border-emerald-500 cursor-pointer">
                <span class="font-mono font-bold text-emerald-400">${esc(h.id)}</span>
                <div class="text-slate-300 mt-0.5">${esc(h.claim)}</div>
              </button>`).join("")}
            </div>` : ""}
          ${directPols.length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Direct Policies (${directPols.length})</div>
              ${directPols.map(p => `<button onclick="selectItem('policy','${p.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-indigo-500 cursor-pointer">
                <span class="font-mono text-indigo-400">${esc(p.id)}</span> ${esc(p.title)}
              </button>`).join("")}
            </div>` : ""}
        `;
      } else if (selected.kind === "value") {
        const v = VALS[selected.id];
        if (!v) return;
        const servingGoals = DATA.goals.filter(g => (g.serves || []).includes(v.id));
        const effectHyps = DATA.hypotheses.filter(h => (h.effects || []).some(e => e.target === v.id));
        const tensionPols = DATA.policies.filter(p => (p.tensions || []).some(t => {
          const tgt = String(t.target || "");
          return tgt.includes(v.id) || tgt.toLowerCase().includes(v.name.toLowerCase());
        }));
        el.innerHTML = `
          <div class="pb-2 border-b border-slate-800">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-violet-400">${esc(v.id)}</span>
              <span class="text-slate-400">${esc(v.source_ref || "Guiding Principle / Axiom")}</span>
            </div>
            <h2 class="text-sm font-semibold text-white mt-1">${esc(v.name)}</h2>
          </div>
          ${v.definition ? `<p class="text-slate-200 leading-relaxed">${esc(v.definition)}</p>` : ""}
          <div class="space-y-1">
            <div class="font-semibold uppercase tracking-wider text-slate-400">Goals Serving ${esc(v.id)} (${servingGoals.length})</div>
            <div class="max-h-48 overflow-y-auto space-y-1 pr-1">
              ${servingGoals.map(g => `<button onclick="selectItem('goal','${g.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-sky-500 cursor-pointer">
                <span class="font-mono text-sky-400">${esc(g.id)}</span> ${esc(g.title)}
              </button>`).join("")}
            </div>
          </div>
          <div class="space-y-1">
            <div class="font-semibold uppercase tracking-wider text-slate-400">Hypothesis Effects (${effectHyps.length})</div>
            <div class="max-h-40 overflow-y-auto space-y-1 pr-1">
              ${effectHyps.map(h => `<button onclick="selectItem('hyp','${h.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-emerald-500 cursor-pointer">
                <span class="font-mono text-emerald-400">${esc(h.id)}</span> ${esc(h.claim)}
              </button>`).join("")}
            </div>
          </div>
          ${tensionPols.length ? `
            <div class="space-y-1">
              <div class="font-semibold uppercase tracking-wider text-slate-400">Policies with Tensions (${tensionPols.length})</div>
              <div class="max-h-40 overflow-y-auto space-y-1 pr-1">
                ${tensionPols.map(p => `<button onclick="selectItem('policy','${p.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-amber-500 cursor-pointer">
                  <span class="font-mono text-indigo-400">${esc(p.id)}</span> ${esc(p.title)}
                </button>`).join("")}
              </div>
            </div>` : ""}
        `;
      }
    }

    function selectItem(kind, id) {
      selected = { kind, id };
      renderAll();
    }

    function toggleFalsify(hid) {
      if (falsifiedHyps.has(hid)) falsifiedHyps.delete(hid);
      else falsifiedHyps.add(hid);
      renderAll();
    }

    function resetFalsifications() {
      falsifiedHyps.clear();
      renderAll();
    }

    function filterByModule(modId) {
      document.getElementById("module-filter").value = modId;
      setTab("policies");
      renderAll();
    }

    function highlightYamlLine(line, query) {
      const escaped = esc(line);
      let html;
      if (/^\s*#/.test(line)) {
        html = `<span class="text-slate-500 italic">${escaped}</span>`;
      } else {
        const m = escaped.match(/^(\s*(?:-\s+)?)([a-zA-Z0-9_]+)(:)(.*)$/);
        if (m) {
          html = `${m[1]}<span class="text-sky-400">${m[2]}</span><span class="text-slate-500">${m[3]}</span>${m[4]}`;
        } else {
          html = escaped;
        }
      }
      if (query) {
        const qEsc = esc(query).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        const re = new RegExp(qEsc, "gi");
        html = html.split(/(<[^>]+>)/g).map(part =>
          part.startsWith("<") ? part : part.replace(re, match => `<mark class="bg-amber-400/30 text-amber-200 rounded px-0.5">${match}</mark>`)
        ).join("");
      }
      return html || " ";
    }

    function renderYaml(scrollToLine = -1) {
      const file = document.getElementById("yaml-file-select").value;
      const text = RAW_YAML[file] || "";
      const lines = text.split("\n");
      const query = document.getElementById("yaml-search").value.trim();
      const qLower = query.toLowerCase();

      yamlMatches = [];
      if (qLower) {
        lines.forEach((ln, idx) => {
          if (ln.toLowerCase().includes(qLower)) yamlMatches.push(idx);
        });
      }
      if (scrollToLine >= 0) {
        yamlHighlightLine = scrollToLine;
      } else if (yamlMatches.length > 0) {
        if (yamlMatchIdx < 0 || yamlMatchIdx >= yamlMatches.length) yamlMatchIdx = 0;
        yamlHighlightLine = yamlMatches[yamlMatchIdx];
      } else {
        yamlMatchIdx = -1;
        yamlHighlightLine = -1;
      }

      document.getElementById("yaml-match-count").textContent =
        qLower ? (yamlMatches.length ? `${yamlMatchIdx + 1}/${yamlMatches.length}` : "0/0") : "";
      document.getElementById("yaml-meta").innerHTML =
        `<span>output/${esc(file)}</span><span>${lines.length.toLocaleString()} lines · ${(text.length / 1024).toFixed(1)} KB</span>`;

      const viewer = document.getElementById("yaml-viewer");
      viewer.innerHTML = lines.map((ln, idx) => {
        const isTarget = idx === yamlHighlightLine;
        return `<div id="yaml-line-${idx}" class="flex ${isTarget ? "bg-indigo-950/70 ring-1 ring-inset ring-indigo-500/60" : "hover:bg-slate-900/70"}">` +
          `<span class="select-none text-slate-600 text-right pr-3 pl-2 w-12 shrink-0 border-r border-slate-800/80">${idx + 1}</span>` +
          `<span class="whitespace-pre px-3 text-slate-200">${highlightYamlLine(ln, query)}</span>` +
          `</div>`;
      }).join("");

      if (yamlHighlightLine >= 0) {
        const targetEl = document.getElementById(`yaml-line-${yamlHighlightLine}`);
        if (targetEl) targetEl.scrollIntoView({ block: "center" });
      }
    }

    function stepYamlMatch(delta) {
      if (!yamlMatches.length) return;
      yamlMatchIdx = (yamlMatchIdx + delta + yamlMatches.length) % yamlMatches.length;
      renderYaml(yamlMatches[yamlMatchIdx]);
    }

    function openYamlForModule(modId) {
      const m = MOD_BY_ID[modId];
      if (!m) return;
      document.getElementById("yaml-file-select").value = m.file;
      document.getElementById("yaml-search").value = "";
      yamlMatchIdx = -1;
      setTab("yaml");
      renderYaml(0);
    }

    function openYamlForItem(modId, itemId) {
      const m = MOD_BY_ID[modId];
      if (!m) return;
      document.getElementById("yaml-file-select").value = m.file;
      document.getElementById("yaml-search").value = itemId;
      const lines = (RAW_YAML[m.file] || "").split("\n");
      const exactIdx = lines.findIndex(ln => new RegExp(`^\\s*-\\s*id:\\s*["']?${itemId}["']?\\s*$`).test(ln));
      const fallbackIdx = exactIdx >= 0 ? exactIdx : lines.findIndex(ln => ln.includes(itemId));
      yamlMatchIdx = 0;
      setTab("yaml");
      renderYaml(fallbackIdx >= 0 ? fallbackIdx : 0);
    }

    async function copyYaml() {
      const file = document.getElementById("yaml-file-select").value;
      const text = RAW_YAML[file] || "";
      const btn = document.getElementById("yaml-copy-btn");
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Copied!";
        setTimeout(() => { btn.textContent = "Copy"; }, 1500);
      } catch {
        btn.textContent = "Copy failed";
        setTimeout(() => { btn.textContent = "Copy"; }, 1500);
      }
    }

    function downloadYaml() {
      const file = document.getElementById("yaml-file-select").value;
      const text = RAW_YAML[file] || "";
      const blob = new Blob([text], { type: "text/yaml;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = file;
      a.click();
      URL.revokeObjectURL(a.href);
    }

    function setTab(tab) {
      activeTab = tab;
      ["policies", "values", "hypotheses", "tensions", "modules", "yaml"].forEach(t => {
        document.getElementById(`view-${t}`).classList.toggle("hidden", t !== tab);
      });
      document.querySelectorAll(".tab-btn").forEach(btn => {
        const active = btn.dataset.tab === tab;
        btn.className = `tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer transition-colors ${
          active ? "bg-indigo-600 text-white border-indigo-500" : "bg-slate-900 text-slate-300 border-slate-700 hover:border-indigo-500"
        }`;
      });
      if (tab === "yaml" && !document.getElementById("yaml-viewer").hasChildNodes()) {
        renderYaml();
      }
    }

    function renderAll() {
      const btn = document.getElementById("reset-sim-btn");
      btn.classList.toggle("hidden", falsifiedHyps.size === 0);
      document.getElementById("falsified-cnt").textContent = falsifiedHyps.size;
      renderPolicies();
      renderValuesAndGoals();
      renderHypotheses();
      renderTensions();
      renderModules();
      renderInspector();
    }

    document.querySelectorAll(".tab-btn").forEach(b => b.addEventListener("click", () => setTab(b.dataset.tab)));
    document.getElementById("search-input").addEventListener("input", renderAll);
    document.getElementById("module-filter").addEventListener("change", renderAll);
    document.getElementById("flag-filter").addEventListener("change", renderAll);
    document.getElementById("yaml-file-select").addEventListener("change", () => { yamlMatchIdx = 0; renderYaml(); });
    document.getElementById("yaml-search").addEventListener("input", () => { yamlMatchIdx = 0; renderYaml(); });
    document.getElementById("yaml-search").addEventListener("keydown", e => {
      if (e.key === "Enter") { e.preventDefault(); stepYamlMatch(e.shiftKey ? -1 : 1); }
    });

    initFilters();
    setTab("values");
    renderAll();
  </script>
</body>
</html>
"""

data_json = json.dumps(DATA).replace("</", "<\\/")
raw_yaml_json = json.dumps(RAW_YAML).replace("</", "<\\/")
out_html = (
    HTML_TEMPLATE
    .replace("__DATA_JSON__", data_json)
    .replace("__RAW_YAML_JSON__", raw_yaml_json)
)
for target in ("explorer.html", "index.html"):
    (BASE / target).write_text(out_html, encoding="utf-8")
    print(f"Wrote {target} ({len(out_html):,} bytes)")
