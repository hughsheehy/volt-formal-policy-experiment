#!/usr/bin/env python3
"""Validate and lint extracted Volt formal policy YAML files."""

import sys
from pathlib import Path
import yaml


def lint_file(path: Path) -> int:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    goals = {g["id"]: g for g in data.get("goals", [])}
    hyps = {h["id"]: h for h in data.get("hypotheses", [])}
    pols = {p["id"]: p for p in data.get("policies", [])}
    vals = {v["id"]: v for v in data.get("values", [])}

    errors = []
    warnings = []

    # Check policy traceability
    backed_goals = set()
    backed_hyps = set()
    for pid, p in pols.items():
        if not p.get("source_ref"):
            errors.append(f"{pid}: missing source_ref")
        impl = p.get("implements", [])
        targ = p.get("targets", [])
        if not impl and not targ:
            errors.append(f"{pid}: orphan policy (no implements or targets)")
        for hid in impl:
            if hid not in hyps:
                errors.append(f"{pid}: unknown hypothesis {hid}")
            else:
                backed_hyps.add(hid)
                for ef in hyps[hid].get("effects", []):
                    if ef["target"] in goals:
                        backed_goals.add(ef["target"])
        for gid in targ:
            if gid not in goals:
                errors.append(f"{pid}: unknown goal {gid}")
            else:
                backed_goals.add(gid)

    for gid in goals:
        if gid not in backed_goals:
            warnings.append(f"{gid}: unbacked goal (no policy targets it)")
    for hid in hyps:
        if hid not in backed_hyps:
            warnings.append(f"{hid}: unused hypothesis")

    # Count inferred vs explicit
    inferred_hyps = sum(1 for h in hyps.values() if h.get("status") == "inferred")
    tensions = sum(len(p.get("tensions", [])) for p in pols.values())
    contested = sum(len(p.get("contested_contradictions", [])) for p in pols.values())
    cross_refs = sum(len(p.get("cross_refs", [])) for p in pols.values())

    print(f"=== Lint Report: {path.name} ===")
    print(f"Goals: {len(goals)} | Hypotheses: {len(hyps)} ({inferred_hyps} inferred) | Policies: {len(pols)}")
    print(f"Cross-refs: {cross_refs} | Declared tensions: {tensions} | Contested contradictions: {contested}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    return 1 if errors else 0


if __name__ == "__main__":
    target = Path(sys.argv[1])
    sys.exit(lint_file(target))
