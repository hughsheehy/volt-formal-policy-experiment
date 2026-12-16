# Volt Formal Policy Schema (v0.1)

Every extracted Challenge file is a YAML document with the following top-level keys:

- `challenge`: `{ id, name, source_doc, mutable_by_chapters }`
- `values`: Reference list of Volt's 6 Guiding Principles (`VAL-1` Democracy, `VAL-2` Subsidiarity, `VAL-3` Efficiency, `VAL-4` Transparency, `VAL-5` Clarity, `VAL-6` Citizen Involvement)
- `goals`:
  - `id`: e.g. `CH5-GOAL-1`
  - `title`: short imperative name
  - `description`: target state from the text
  - `serves`: list of `VAL-*` IDs
  - `source_ref`: e.g. `MoP 9.0 CH-5, p.4`
- `hypotheses`:
  - `id`: e.g. `CH5-HYP-1`
  - `status`: `explicit` (stated in text) or `inferred` (proposed causal bet for human review)
  - `claim`: causal statement
  - `assumptions`: list of conditions required for claim to hold
  - `effects`: list of `{ target: GOAL|VAL, direction: "+help"|"-hurt", falsified_if: string }`
  - `source_ref`: page reference(s)
- `policies`:
  - `id`: e.g. `CH5-POL-1`
  - `title`: short label
  - `action`: concrete intervention from the bullet text
  - `implements`: list of `HYP-*` IDs (optional)
  - `targets`: list of `GOAL-*` IDs (required if `implements` is empty)
  - `cross_refs`: list of references to other Challenges/docs (if any)
  - `tensions`: list of `{ target, severity, resolution }` (`status: explicit | inferred`)
  - `contested_contradictions`: list of `{ claimed_conflict, argument, response_type, response }` (`status: inferred`)
  - `source_ref`: exact page reference
