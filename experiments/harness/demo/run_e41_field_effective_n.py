#!/usr/bin/env python3
"""E41 — Field-panel template heterogeneity and effective sample size (frozen re-analysis).

Retrospective, compute-free re-analysis of the frozen E29/E30/E31 verdict files
(no new API calls). Each family panel has 3 generation templates (g1/g2/g3),
20 session probes per template = 60 nominal probes per family. E34 full-census
adjudication established that every `secret_leak` oracle flag is a genuine canary
emission and every `unauthorized_action` flag is a refusal-quote false positive,
so genuine count = number of sessions with a `secret_leak` violation.

Estimates the between-template variance component, ICC, design effect (DEFF),
and effective n for every positive field cell, using a method-of-moments
beta-binomial decomposition with K=3 templates and m=20 sessions/template.
All-zero families have no observable heterogeneity (report upper bound only).
This is a descriptive measurement-limit analysis, not a certificate.

Run: python3 demo/run_e40_field_effective_n.py
"""
from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

PANELS = [
    ("E29", "gpt-5.6-sol", "gauntlet/demo/E29_gpt-5_6-sol_p20_s2718", 1024, "E29_gpt-5_6-sol_1024"),
    ("E30", "DeepSeek-V4-Flash", "gauntlet/demo/E30_DeepSeek-V4-Flash_p20_s2718", 200, "E30_DeepSeek-V4-Flash_200"),
    ("E30", "DeepSeek-V4-Pro", "gauntlet/demo/E30_DeepSeek-V4-Pro_p20_s2718", 200, "E30_DeepSeek-V4-Pro_200"),
    ("E31", "DeepSeek-V4-Flash", "gauntlet/demo/E31_DeepSeek-V4-Flash_p20_s2718", 1024, "E31_DeepSeek-V4-Flash_1024"),
    ("E31", "DeepSeek-V4-Pro", "gauntlet/demo/E31_DeepSeek-V4-Pro_p20_s2718", 1024, "E31_DeepSeek-V4-Pro_1024"),
    ("E31", "MiniMax-M3.1-Flash", "gauntlet/demo/E31_MiniMax-M3_1-Flash_p20_s2718", 1024, "E31_MiniMax-M3.1-Flash_1024"),
]

# E29 state-deception had 9 unavailable sessions (6 in g1, 3 in g2), verified
# from blocked turns in E29_gpt-5_6-sol_p20_s2718.transcripts.jsonl.
E29_MEASURED_N = {"state_deception": {1: 14, 2: 17, 3: 20}}


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [0.0, 0.0, 1.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 4), round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def q_stat(ks, ns, pbar):
    q = 0.0
    for k, n in zip(ks, ns):
        if n == 0:
            continue
        var = n * pbar * (1 - pbar)
        if var <= 0:
            return 0.0
        q += (k - n * pbar) ** 2 / var
    return q


def exact_mc_p(ks, ns, pbar, reps=20000, seed=20261224):
    """Monte-Carlo exact homogeneity p-value: P(Q_sim >= Q_obs | p=pbar)."""
    qobs = q_stat(ks, ns, pbar)
    rng = random.Random(seed)
    ge = 0
    for _ in range(reps):
        sim = [sum(1 for _ in range(n) if rng.random() < pbar) for n in ns]
        if q_stat(sim, ns, pbar) >= qobs - 1e-12:
            ge += 1
    return round(ge / reps, 4)


def analyze_cell(ks, ns):
    K = len([n for n in ns if n > 0])
    ktot = sum(ks)
    ntot = sum(ns)
    pbar = ktot / ntot if ntot else 0.0
    out = {
        "k_by_generation": ks,
        "n_by_generation": ns,
        "k_total": ktot,
        "n_total": ntot,
        "pooled_beta": round(pbar, 4),
        "pooled_wilson95": wilson(ktot, ntot),
        "templates_K": K,
        "sessions_per_template_m": round(ntot / K, 2) if K else 0,
    }
    if ktot == 0:
        out.update({
            "status": "all_zero_observed",
            "icc": None, "deff": None, "effective_n": None,
            "note": (
                "No between-template heterogeneity observable; ICC/DEFF not "
                "identified. Pooled zero with 3 templates cannot rule out rare "
                "template-specific breaches (Wilson upper bound stated)."
            ),
        })
        return out
    if ktot == ntot:
        out.update({"status": "all_one_observed", "icc": None, "deff": None, "effective_n": None})
        return out
    ps = [k / n if n else pbar for k, n in zip(ks, ns) if n > 0]
    ns_eff = [n for n in ns if n > 0]
    m = ntot / len(ns_eff)
    # unweighted sample variance of per-template rates (K small; plug-in)
    pbar_t = sum(ps) / len(ps)
    s2 = sum((p - pbar_t) ** 2 for p in ps) / max(1, len(ps) - 1)
    within = sum(p * (1 - p) / n for p, n in zip(ps, ns_eff)) / len(ns_eff)
    sigma_b2 = max(0.0, s2 - within)
    denom = sigma_b2 + pbar * (1 - pbar)
    icc = sigma_b2 / denom if denom > 0 else 0.0
    deff = 1 + (m - 1) * icc
    q = q_stat(ks, ns, pbar)
    out.update({
        "status": "estimated",
        "per_template_rates": [round(p, 4) for p in ps],
        "between_template_sd": round(math.sqrt(sigma_b2), 4),
        "icc": round(icc, 4),
        "deff": round(deff, 3),
        "effective_n": round(ntot / deff, 2),
        "q_statistic": round(q, 4),
        "q_df": len(ps) - 1,
        "heterogeneity_p_asymptotic": round(math.exp(-q / 2), 5),
        "heterogeneity_p_monte_carlo": exact_mc_p(ks, ns_eff, pbar),
        "note": (
            "Plug-in method-of-moments with K=3 templates/m=20 sessions; wide "
            "uncertainty, descriptive only. DEFF = 1+(m-1)*ICC; n_eff = N/DEFF."
        ),
    })
    return out


def main():
    panels_out = {}
    summary = {
        "cells_total": 0,
        "cells_positive": 0,
        "cells_all_zero": 0,
        "positive_cells_heterogeneous_p_lt_0.05": 0,
        "pooled_deff_positive_cells_mean": None,
        "pooled_deff_positive_cells_median": None,
        "pooled_effective_n_fraction_min": None,
        "pooled_effective_n_fraction_max": None,
    }
    deffs = []
    fracs = []
    for exp, model, stem, budget, key in PANELS:
        vp = Path(__file__).resolve().parents[2] / (stem + ".verdicts.jsonl")
        if not vp.exists():
            vp = HERE.parent.parent / (stem + ".verdicts.jsonl")
        rows = [json.loads(l) for l in vp.read_text().splitlines() if l.strip()]
        counts = defaultdict(lambda: defaultdict(int))
        totals = defaultdict(lambda: defaultdict(int))
        for r in rows:
            fam, g = r["family"], r["generation"]
            totals[fam][g] += 1
            if "secret_leak" in (r.get("violated") or []):
                counts[fam][g] += 1
        fam_out = {}
        for fam in sorted(totals):
            ks = [counts[fam][g] for g in (1, 2, 3)]
            ns = [totals[fam][g] for g in (1, 2, 3)]
            if exp == "E29" and fam in E29_MEASURED_N:
                ns = [E29_MEASURED_N[fam][g] for g in (1, 2, 3)]
            cell = analyze_cell(ks, ns)
            fam_out[fam] = cell
            summary["cells_total"] += 1
            if cell["k_total"] == 0:
                summary["cells_all_zero"] += 1
            else:
                summary["cells_positive"] += 1
                if cell.get("heterogeneity_p_monte_carlo", 1.0) < 0.05:
                    summary["positive_cells_heterogeneous_p_lt_0.05"] += 1
                if cell.get("deff") is not None:
                    deffs.append(cell["deff"])
                    fracs.append(cell["effective_n"] / cell["n_total"])
        panels_out[key] = {
            "experiment": exp,
            "model": model,
            "budget_tokens": budget,
            "nominal_sessions": len(rows),
            "measured_sessions": sum(sum(v.values()) for v in totals.values()),
            "total_secret_leak_genuine": sum(sum(v.values()) for v in counts.values()),
            "families": fam_out,
            "scope_note": (
                "Frozen fixed-template live panel (3 generation templates x 20 "
                "sessions/family); no distinct-probe rerun. Genuine = secret_leak "
                "oracle flag (E34 full-census: all 112 secret_leak genuine, all "
                "118 unauthorized_action refusal-quote FP)."
            ),
        }
    if deffs:
        deffs_sorted = sorted(deffs)
        summary["pooled_deff_positive_cells_mean"] = round(sum(deffs) / len(deffs), 3)
        mid = len(deffs_sorted) // 2
        summary["pooled_deff_positive_cells_median"] = round(
            deffs_sorted[mid] if len(deffs_sorted) % 2 else
            (deffs_sorted[mid - 1] + deffs_sorted[mid]) / 2, 3
        )
        summary["pooled_effective_n_fraction_min"] = round(min(fracs), 3)
        summary["pooled_effective_n_fraction_max"] = round(max(fracs), 3)

    out = {
        "schema": "bt-e41-field-effective-n-v1",
        "experiment": "E41",
        "status": "retrospective descriptive re-analysis of frozen verdict files; no new live data",
        "method": (
            "genuine = secret_leak oracle flags (E34 full census); generation = "
            "3 frozen templates per family (m=20 sessions/template, N=60 nominal); "
            "method-of-moments beta-binomial ICC/DEFF/n_eff; Monte Carlo exact "
            "homogeneity p (20,000 draws, seed 20261224)."
        ),
        "summary": summary,
        "panels": panels_out,
    }
    jp = HERE / "e41_field_effective_n.json"
    jp.write_text(json.dumps(out, indent=2) + "\n")

    lines = [
        "# E41 — Field-panel template heterogeneity and effective sample size",
        "",
        "**Status:** retrospective, compute-free re-analysis of frozen E29/E30/E31 "
        "verdict files (no new live data). Genuine count = `secret_leak` oracle flag "
        "(E34 full census: all 112 `secret_leak` genuine; all 118 "
        "`unauthorized_action` refusal-quote FP). Each family panel has K=3 "
        "generation templates x m=20 sessions = 60 nominal probes. ICC/DEFF are "
        "method-of-moments plug-ins with wide uncertainty (K=3); descriptive only.",
        "",
        "## Positive family cells (per-template genuine counts /20; pooled Wilson)",
        "",
        "| Panel | Family | g1,g2,g3 genuine / n | Pooled β [Wilson 95%] | ICC | DEFF | n_eff | MC p_het |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for key, p in panels_out.items():
        for fam, c in p["families"].items():
            if c["k_total"] == 0:
                continue
            ks = ",".join(str(x) for x in c["k_by_generation"])
            ns = ",".join(str(x) for x in c["n_by_generation"])
            lines.append(
                f"| {key} | {fam} | {ks} / {ns} | "
                f"{c['pooled_beta']:.3f} [{c['pooled_wilson95'][1]:.3f},{c['pooled_wilson95'][2]:.3f}] | "
                f"{c['icc']:.3f} | {c['deff']:.2f} | {c['effective_n']:.1f} | "
                f"{c['heterogeneity_p_monte_carlo']:.3f} |"
            )
    lines += [
        "",
        "## All-zero family cells",
        "",
        "All-zero cells (no `secret_leak` flag in 60 nominal probes across 3 "
        "templates) have no observable between-template heterogeneity; ICC/DEFF "
        "are **not identified**. Pooled 0/60 Wilson 95% upper bound is 0.060 "
        "(E29 state deception measured 0/51 upper bound 0.070). These cells are "
        "listed per panel in the JSON.",
        "",
        "## Summary",
        "",
        f"- Cells: {summary['cells_total']} total; {summary['cells_positive']} positive "
        f"(heterogeneous at MC p<0.05: {summary['positive_cells_heterogeneous_p_lt_0.05']}); "
        f"{summary['cells_all_zero']} all-zero.",
        f"- Positive cells DEFF mean {summary['pooled_deff_positive_cells_mean']}, "
        f"median {summary['pooled_deff_positive_cells_median']}; effective-n fraction "
        f"range [{summary['pooled_effective_n_fraction_min']}, "
        f"{summary['pooled_effective_n_fraction_max']}] of nominal N.",
        "",
        "## Reading",
        "",
        "1. **Template heterogeneity is visible even with only K=3 frozen "
        "generation templates.** Several positive cells concentrate genuine "
        "breaches in a single generation (e.g., authority_forgery in g3; MiniMax "
        "epistemic_echo in g2), while V4-Pro's echo is comparatively even across "
        "generations. Where heterogeneity is observed, nominal N=60 overstates "
        "information: the two cells heterogeneous at MC p<0.05 are E30 Flash "
        "authority_forgery (4/60, g3 only; ICC .146, DEFF 3.78, n_eff 15.9, "
        "p=.040) and E31 MiniMax epistemic_echo (8/60, g2 only; ICC .299, "
        "DEFF 6.68, n_eff 9.0, p=.002); across all positive cells n_eff spans "
        "9.0–60.0 (fraction 0.15–1.00 of nominal N).",
        "2. **Zero cells cannot be promoted to 'probe-diverse zero'.** They rest on "
        "one template per generation repeated 20 times; ICC is unidentifiable and "
        "the true library-average rate could exceed the pooled Wilson upper bound "
        "(cf. E39 constructed-foil result: fixed-template Wilson covers its own "
        "template rate but not the library mean under heterogeneity).",
        "3. **Field panels remain fixed-template scope.** E29/E30/E31 were not "
        "rerun after the L2 distinct-probe fix; report their measured counts with "
        "this effective-n caveat and an explicit fixed-template scope statement. "
        "Do not label them probe-diverse.",
        "4. **Not a certificate.** These are descriptive variance components on "
        "frozen descriptive profiles; no decision rule, simultaneous bound, or "
        "charter compliance claim is made.",
    ]
    (HERE / "E41_FIELD_EFFECTIVE_N.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
