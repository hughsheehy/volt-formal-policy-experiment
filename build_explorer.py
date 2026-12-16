#!/usr/bin/env python3
"""Build self-contained explorer.html embedding data.json for all 491 Volt Europa policies."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = json.loads((BASE / "data.json").read_text(encoding="utf-8"))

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
        <button data-tab="policies" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Policies</button>
        <button data-tab="hypotheses" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Hypotheses &amp; Goals</button>
        <button data-tab="tensions" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Hotspots &amp; Tensions</button>
        <button data-tab="modules" class="tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer">Modules</button>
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

        <!-- TAB 2: HYPOTHESES & GOALS -->
        <div id="view-hypotheses" class="hidden space-y-4 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 3: HOTSPOTS & TENSIONS -->
        <div id="view-tensions" class="hidden space-y-4 max-h-[72vh] overflow-y-auto pr-1"></div>

        <!-- TAB 4: MODULES -->
        <div id="view-modules" class="hidden grid grid-cols-1 sm:grid-cols-2 gap-3"></div>

      </main>

      <!-- Right Inspector -->
      <aside class="lg:col-span-4 bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3 min-w-0 sticky top-4">
        <div id="inspector" class="space-y-3 text-xs"></div>
      </aside>

    </div>
  </div>

  <script>
    const DATA = __DATA_JSON__;
    const GOALS = Object.fromEntries(DATA.goals.map(g => [g.id, g]));
    const HYPS = Object.fromEntries(DATA.hypotheses.map(h => [h.id, h]));
    const POLS = Object.fromEntries(DATA.policies.map(p => [p.id, p]));
    const VALS = Object.fromEntries(DATA.values.map(v => [v.id, v]));

    let activeTab = "policies";
    let selected = { kind: "policy", id: DATA.policies[0]?.id };
    const falsifiedHyps = new Set();

    function esc(s) {
      return String(s ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
    }

    function isPolicyImpacted(p) {
      return (p.implements || []).some(hid => falsifiedHyps.has(hid));
    }

    function initFilters() {
      const modSel = document.getElementById("module-filter");
      DATA.modules.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m.id;
        opt.textContent = `${m.id}: ${m.name} (${m.pol_count})`;
        modSel.appendChild(opt);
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
          <div class="text-xs text-slate-400">${m.goal_count} Goals · ${m.hyp_count} Hypotheses · ${m.pol_count} Policies</div>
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
              <span class="text-slate-400">${esc(p.source_ref)}</span>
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
                return `<div class="p-2 rounded border border-slate-800 bg-slate-950">
                  <span class="font-mono font-bold text-sky-400">${esc(gid)}</span>: ${esc(g?.title || "")}
                </div>`;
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
            <div class="flex items-center justify-between">
              <span class="font-mono font-bold text-emerald-400">${esc(h.id)}</span>
              <span class="text-slate-400">${esc(h.source_ref)}</span>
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
              ${h.effects.map(e => `<div class="p-2 rounded border border-slate-800 bg-slate-950 space-y-0.5">
                <div class="flex justify-between"><span class="font-mono text-sky-400">${esc(e.target)}</span><span class="${e.direction==="+help"?"text-emerald-400":"text-rose-400"}">${esc(e.direction)}</span></div>
                ${e.falsified_if ? `<div class="text-slate-400"><strong>Falsified if:</strong> ${esc(e.falsified_if)}</div>` : ""}
              </div>`).join("")}
            </div>` : ""}
          <div class="space-y-1">
            <div class="font-semibold uppercase tracking-wider text-slate-400">Dependent Policies (${linkedPols.length})</div>
            ${linkedPols.map(p => `<button onclick="selectItem('policy','${p.id}')" class="block w-full text-left p-1.5 rounded border border-slate-800 bg-slate-950 hover:border-indigo-500 cursor-pointer">
              <span class="font-mono text-indigo-400">${esc(p.id)}</span> ${esc(p.title)}
            </button>`).join("")}
          </div>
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

    function setTab(tab) {
      activeTab = tab;
      ["policies", "hypotheses", "tensions", "modules"].forEach(t => {
        document.getElementById(`view-${t}`).classList.toggle("hidden", t !== tab);
      });
      document.querySelectorAll(".tab-btn").forEach(btn => {
        const active = btn.dataset.tab === tab;
        btn.className = `tab-btn text-xs px-3 py-1.5 rounded-md font-medium border cursor-pointer transition-colors ${
          active ? "bg-indigo-600 text-white border-indigo-500" : "bg-slate-900 text-slate-300 border-slate-700 hover:border-indigo-500"
        }`;
      });
    }

    function renderAll() {
      const btn = document.getElementById("reset-sim-btn");
      btn.classList.toggle("hidden", falsifiedHyps.size === 0);
      document.getElementById("falsified-cnt").textContent = falsifiedHyps.size;
      renderPolicies();
      renderHypotheses();
      renderTensions();
      renderModules();
      renderInspector();
    }

    document.querySelectorAll(".tab-btn").forEach(b => b.addEventListener("click", () => setTab(b.dataset.tab)));
    document.getElementById("search-input").addEventListener("input", renderAll);
    document.getElementById("module-filter").addEventListener("change", renderAll);
    document.getElementById("flag-filter").addEventListener("change", renderAll);

    initFilters();
    setTab("policies");
    renderAll();
  </script>
</body>
</html>
"""

out_html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(DATA))
(BASE / "explorer.html").write_text(out_html, encoding="utf-8")
print(f"Wrote explorer.html ({len(out_html):,} bytes)")
