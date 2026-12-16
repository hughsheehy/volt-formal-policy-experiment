# Volt Europa — Formal Policy Model (Prototype)

A structured, traceable YAML formalization of **Volt Europa's** published policy documentation (**Mapping of Policies 9.0** + **Policy Portfolio** documents, 15 PDFs / 488 pages).

## Corpus Summary
- **14 YAML Modules** in `output/`:
  - **MoP 9.0 Challenges 1–5 + 5+1**
  - **Policy Portfolios**: Energy & Climate, Space Policy, Electoral Reform, European Constitution, Economic Vision, Live Animal Transport, Amsterdam Declaration, 2024 EU Campaign Narrative
- **97 Goals**, **103 Hypotheses** (85 explicit, 18 inferred), **491 Policies**, **109 Cross-References**, **63 Declared Tensions**, and **27 Contested Contradictions** — all anchored to exact PDF page numbers (`source_ref`).

## Files
- `schema.md` — Formal YAML schema (`Goals`, `Hypotheses`, `Policies`, `Tensions`, `Contested Contradictions`, `explicit` vs `inferred` tags).
- `output/*.yaml` — Extracted, linted policy modules.
- `CROSS_ANALYSIS.md` — Guiding Principle hotspots (`VAL-1`..`VAL-6`) and cross-document topic overlaps.
- `explorer.html` — Self-contained interactive Explorer UI (open directly in any browser).
- `fetch_and_chunk.py` — Downloads the 15 PDFs and splits them into page-anchored chunks.
- `lint_policy.py` — Validates YAML syntax, `source_ref`s, and orphan/unbacked nodes.
- `cross_analyze.py` — Generates `CROSS_ANALYSIS.md` and `data.json`.
- `build_explorer.py` — Bundles `data.json` into `explorer.html`.

## Quick Usage
```bash
python3 lint_policy.py output/challenge_5_citizen_empowerment.yaml
python3 cross_analyze.py
python3 build_explorer.py
```
