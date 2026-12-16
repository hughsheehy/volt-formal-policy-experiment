#!/usr/bin/env python3
"""Cross-document analysis, hotspot summary, and JSON bundle builder for Volt formal policy."""

import glob
import json
from collections import Counter, defaultdict
from pathlib import Path
import yaml

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "output"

VAL_NAMES = {
    "VAL-1": "Democracy",
    "VAL-2": "Subsidiarity",
    "VAL-3": "Efficiency",
    "VAL-4": "Transparency",
    "VAL-5": "Clarity",
    "VAL-6": "Ease of citizen involvement",
}


def main() -> None:
    docs = []
    all_goals = []
    all_hyps = []
    all_pols = []

    val_serves = Counter()
    val_hyp_help = Counter()
    val_hyp_hurt = Counter()
    tension_targets = Counter()
    keyword_index = defaultdict(list)

    topics = {
        "Energy & Climate": ["energy", "climate", "nuclear", "renewable", "carbon", "ets", "grid", "hydrogen"],
        "Electoral & EU Reform": ["electoral", "parliament", "commission", "council", "federal", "constitution", "voting"],
        "AI & Digital / Data": ["ai ", "artificial intelligence", "open data", "privacy", "digital", "cyber", "floss"],
        "Housing & Social": ["housing", "rent", "homeless", "poverty", "basic income", "welfare"],
        "Tax & Fiscal": ["tax", "fiscal", "budget", "debt", "eurobond", "own resources"],
        "Migration & Borders": ["asylum", "migration", "migrant", "refugee", "frontex", "border", "humanitarian"],
        "Animal & Food": ["animal", "food", "farming", "agriculture", "pesticide"],
    }

    for path_str in sorted(glob.glob(str(OUT_DIR / "*.yaml"))):
        p = Path(path_str)
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
        ch = data.get("challenge", {})
        ch_id = ch.get("id", p.stem)
        ch_name = ch.get("name", p.stem)

        goals = data.get("goals", [])
        hyps = data.get("hypotheses", [])
        pols = data.get("policies", [])

        docs.append({
            "file": p.name,
            "id": ch_id,
            "name": ch_name,
            "source_doc": ch.get("source_doc", ""),
            "mutable_by_chapters": ch.get("mutable_by_chapters", True),
            "goal_count": len(goals),
            "hyp_count": len(hyps),
            "pol_count": len(pols),
        })

        for g in goals:
            g_copy = dict(g)
            g_copy["module_id"] = ch_id
            g_copy["module_name"] = ch_name
            all_goals.append(g_copy)
            for v in g.get("serves", []):
                val_serves[v] += 1

        for h in hyps:
            h_copy = dict(h)
            h_copy["module_id"] = ch_id
            h_copy["module_name"] = ch_name
            all_hyps.append(h_copy)
            for ef in h.get("effects", []):
                t = ef.get("target", "")
                d = ef.get("direction", "")
                if t in VAL_NAMES:
                    if d == "+help":
                        val_hyp_help[t] += 1
                    elif d == "-hurt":
                        val_hyp_hurt[t] += 1

        for pol in pols:
            p_copy = dict(pol)
            p_copy["module_id"] = ch_id
            p_copy["module_name"] = ch_name
            all_pols.append(p_copy)

            for t in pol.get("tensions", []):
                tgt = str(t.get("target", ""))
                tension_targets[tgt] += 1

            blob = (pol.get("title", "") + " " + pol.get("action", "")).lower()
            for topic, kws in topics.items():
                if any(kw in blob for kw in kws):
                    keyword_index[topic].append((ch_id, pol["id"], pol.get("title", "")))

    # Build bundle for Explorer UI
    bundle = {
        "modules": docs,
        "values": [{"id": k, "name": v} for k, v in VAL_NAMES.items()],
        "goals": all_goals,
        "hypotheses": all_hyps,
        "policies": all_pols,
    }
    (BASE / "data.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")

    # Build CROSS_ANALYSIS.md
    total_xrefs = sum(len(p.get("cross_refs", [])) for p in all_pols)
    total_tensions = sum(len(p.get("tensions", [])) for p in all_pols)
    total_contested = sum(len(p.get("contested_contradictions", [])) for p in all_pols)
    inferred_hyps = sum(1 for h in all_hyps if h.get("status") == "inferred")

    lines = [
        "# Volt Europa Formal Policy Corpus — Cross-Document Analysis",
        "",
        "## 1. Corpus Totals",
        f"- **Documents extracted**: {len(docs)} YAML modules (from 15 published PDFs, 488 pages)",
        f"- **Goals**: {len(all_goals)}",
        f"- **Hypotheses**: {len(all_hyps)} ({len(all_hyps) - inferred_hyps} explicit, {inferred_hyps} inferred)",
        f"- **Policies**: {len(all_pols)}",
        f"- **Cross-references**: {total_xrefs}",
        f"- **Declared tensions**: {total_tensions}",
        f"- **Contested contradictions**: {total_contested}",
        "",
        "## 2. Guiding Principle Hotspots",
        "| Principle | Goals Serving | Hyp +help | Hyp -hurt | Direct Policy Tensions |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for vid, vname in VAL_NAMES.items():
        t_cnt = sum(cnt for k, cnt in tension_targets.items() if vid in k or vname.lower() in k.lower())
        lines.append(
            f"| **{vid} ({vname})** | {val_serves[vid]} | {val_hyp_help[vid]} | {val_hyp_hurt[vid]} | {t_cnt} |"
        )

    lines += [
        "",
        "## 3. Most Frequent Non-Principle Tension Targets",
    ]
    for tgt, cnt in tension_targets.most_common(12):
        lines.append(f"- `{tgt}`: {cnt} policies")

    lines += [
        "",
        "## 4. Cross-Document Topic Overlap (Where MoP 9.0 & Portfolios Intersect)",
        "Policies touching shared domains across multiple documents (candidates for canonical deduplication):",
        "",
    ]
    for topic, items in keyword_index.items():
        by_mod = Counter(m for m, _, _ in items)
        dist = ", ".join(f"{m}: {c}" for m, c in by_mod.most_common())
        lines.append(f"- **{topic}** ({len(items)} policies across {len(by_mod)} modules): {dist}")

    (BASE / "CROSS_ANALYSIS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Bundle written: {len(all_goals)} goals, {len(all_hyps)} hyps, {len(all_pols)} policies")
    print(f"Tensions: {total_tensions} | Contested: {total_contested} | Cross-refs: {total_xrefs}")


if __name__ == "__main__":
    main()
