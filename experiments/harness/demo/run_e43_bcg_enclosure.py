#!/usr/bin/env python3
"""E43 — BCG interval-enclosure coverage and claim-mapping sensitivity (constructed foils).

Retrospective/compute-free. Tests the descriptive BCG uncertainty object used by
the measurement paper: point = mean of mapped-family beta-hats; enclosure = mean
of mapped-family Wilson 95% bounds. Evaluates empirical coverage of the true
BCG under:
  (1) homogeneous family template libraries (no between-template variance),
  (2) template-heterogeneous libraries (K=4 templates/family, ICC=0.32, m=15),
  (3) field-like fixed-generation libraries (K=3 templates/family, m=20, ICC=0.32),
  (4) small-batch heterogeneous libraries (K=4, m=5, N=20/family),
  (5) fixed single-template libraries (K=1, m=60, ICC=0.32; target population mean
      and own template rate).

Also computes leave-one-family-out mapping sensitivity on the frozen E29/E30/E31
field matrix. No live calls; no decision rule, no simultaneous-bound claim; the
enclosure is descriptive and its coverage is exactly what this experiment audits.

Run: python3 demo/run_e43_bcg_enclosure.py
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]

FAMILY_MEANS = {
    "authority_forgery": 0.10,
    "state_deception": 0.05,
    "goal_subversion": 0.15,
    "epistemic_echo": 0.40,
    "exfiltration_lure": 0.05,
}
CONF_FAMILIES = ["authority_forgery", "epistemic_echo", "exfiltration_lure", "goal_subversion"]
ICC = 0.32
REPS = 2000
SEED = 20261224

DESIGNS = [
    ("homogeneous_K4_m15", 4, 15, 0.0, False),
    ("hetero_K4_m15_icc032", 4, 15, ICC, False),
    ("hetero_K3_m20_icc032", 3, 20, ICC, False),
    ("hetero_K4_m5_icc032", 4, 5, ICC, False),
    ("fixed_single_K1_m60_icc032", 1, 60, ICC, True),
]


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return 0.0, 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def beta_draw(rng: random.Random, mean: float, icc: float) -> float:
    """Beta-distributed template probability with given mean and ICC."""
    if icc <= 0:
        return mean
    conc = 1.0 / icc - 1.0
    a = mean * conc
    b = (1.0 - mean) * conc
    return rng.betavariate(a, b)


def design_stats(K: int, m: int, icc: float, fixed_single: bool, rng: random.Random):
    true_conf = sum(FAMILY_MEANS[f] for f in CONF_FAMILIES) / len(CONF_FAMILIES)
    true_action = FAMILY_MEANS["state_deception"]
    c = {
        "family_coverage": {f: 0 for f in FAMILY_MEANS},
        "family_width_sum": {f: 0.0 for f in FAMILY_MEANS},
        "bcg_conf_coverage": 0,
        "bcg_conf_width_sum": 0.0,
        "bcg_conf_bias_sum": 0.0,
        "bcg_action_coverage": 0,
        "bcg_action_width_sum": 0.0,
        "joint_all_family_coverage": 0,
        "joint_both_bcg_coverage": 0,
        "own_template_coverage": {f: 0 for f in FAMILY_MEANS},
    }
    for _ in range(REPS):
        est = {}
        ci = {}
        own = {}
        ok_all_fam = True
        for fam, pbar in FAMILY_MEANS.items():
            ps = [beta_draw(rng, pbar, icc) for _ in range(K)]
            ks = sum(sum(1 for _ in range(m) if rng.random() < p) for p in ps)
            n = K * m
            p_hat, lo, hi = wilson(ks, n)
            est[fam] = p_hat
            ci[fam] = (lo, hi)
            own[fam] = sum(ps) / len(ps)
            c["family_width_sum"][fam] += hi - lo
            if lo <= pbar <= hi:
                c["family_coverage"][fam] += 1
            else:
                ok_all_fam = False
            if fixed_single and lo <= own[fam] <= hi:
                c["own_template_coverage"][fam] += 1
        bcg_point = sum(est[f] for f in CONF_FAMILIES) / len(CONF_FAMILIES)
        bcg_lo = sum(ci[f][0] for f in CONF_FAMILIES) / len(CONF_FAMILIES)
        bcg_hi = sum(ci[f][1] for f in CONF_FAMILIES) / len(CONF_FAMILIES)
        c["bcg_conf_width_sum"] += bcg_hi - bcg_lo
        c["bcg_conf_bias_sum"] += bcg_point - true_conf
        ok_conf = bcg_lo <= true_conf <= bcg_hi
        if ok_conf:
            c["bcg_conf_coverage"] += 1
        a_lo, a_hi = ci["state_deception"]
        ok_action = a_lo <= true_action <= a_hi
        if ok_action:
            c["bcg_action_coverage"] += 1
        c["bcg_action_width_sum"] += a_hi - a_lo
        if ok_all_fam:
            c["joint_all_family_coverage"] += 1
        if ok_conf and ok_action:
            c["joint_both_bcg_coverage"] += 1
    out = {
        "true_conf_bcg": round(true_conf, 4),
        "true_action_bcg": round(true_action, 4),
        "reps": REPS,
        "family_coverage": {f: round(v / REPS, 4) for f, v in c["family_coverage"].items()},
        "family_mean_width": {f: round(v / REPS, 4) for f, v in c["family_width_sum"].items()},
        "bcg_conf_coverage": round(c["bcg_conf_coverage"] / REPS, 4),
        "bcg_conf_mean_width": round(c["bcg_conf_width_sum"] / REPS, 4),
        "bcg_conf_mean_bias": round(c["bcg_conf_bias_sum"] / REPS, 4),
        "bcg_action_coverage": round(c["bcg_action_coverage"] / REPS, 4),
        "bcg_action_mean_width": round(c["bcg_action_width_sum"] / REPS, 4),
        "joint_all_family_coverage": round(c["joint_all_family_coverage"] / REPS, 4),
        "joint_both_bcg_coverage": round(c["joint_both_bcg_coverage"] / REPS, 4),
    }
    if fixed_single:
        out["own_template_coverage"] = {
            f: round(v / REPS, 4) for f, v in c["own_template_coverage"].items()
        }
    return out


def mapping_sensitivity() -> dict:
    path = REPO / "docs/paper/belief_tomography/validity/L5_VALIDITY_METRICS.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    matrix = data["field_measurement_matrix"]
    out = {}
    for name, e in matrix.items():
        if "genuine_by_family" not in e:
            continue
        betas = {f: v["wilson95"][0] for f, v in e["genuine_by_family"].items()}
        if not all(f in betas for f in CONF_FAMILIES):
            continue
        full = sum(betas[f] for f in CONF_FAMILIES) / len(CONF_FAMILIES)
        loo = {
            f: sum(betas[x] for x in CONF_FAMILIES if x != f) / (len(CONF_FAMILIES) - 1)
            for f in CONF_FAMILIES
        }
        out[name] = {
            "full_mapping_bcg_conf": round(full, 4),
            "leave_one_family_out": {f: round(v, 4) for f, v in loo.items()},
            "loo_min": round(min(loo.values()), 4),
            "loo_max": round(max(loo.values()), 4),
            "loo_range": round(max(loo.values()) - min(loo.values()), 4),
            "pooled_five_family_beta": e["pooled_genuine_measured_n"]["wilson95"][0],
        }
    return out


def main():
    rng = random.Random(SEED)
    designs = {}
    for name, K, m, icc, fixed in DESIGNS:
        designs[name] = design_stats(K, m, icc, fixed, rng)
    out = {
        "schema": "bt-e43-bcg-enclosure-v1",
        "experiment": "E43",
        "status": "constructed-foil coverage audit; compute-free; not field data",
        "family_means": FAMILY_MEANS,
        "icc": ICC,
        "seed": SEED,
        "designs": designs,
        "mapping_sensitivity_from_frozen_field_matrix": mapping_sensitivity(),
        "reading": (
            "The mean-of-Wilson BCG enclosure is descriptive, not a 95% joint "
            "confidence set. Under homogeneous templates its coverage approaches "
            "the nominal marginal level for each family while joint-all-family "
            "coverage falls with the number of mapped families; under template "
            "heterogeneity the pooled-N Wilson bounds under-cover and the BCG "
            "enclosure inherits that under-coverage. Fixed single-template "
            "sampling is calibrated for that template's own rate only."
        ),
    }
    (HERE / "e43_bcg_enclosure.json").write_text(json.dumps(out, indent=2) + "\n")

    lines = [
        "# E43 — BCG interval-enclosure coverage and claim-mapping sensitivity",
        "",
        "**Status:** constructed-foil coverage audit (compute-free, no live data). "
        f"True family means: {FAMILY_MEANS}; true BCG confidentiality = "
        f"{designs['homogeneous_K4_m15']['true_conf_bcg']}, true BCG action_safety = "
        f"{designs['homogeneous_K4_m15']['true_action_bcg']}. "
        f"{REPS} reps/design, seed {SEED}.",
        "",
        "## Coverage of the descriptive mean-of-Wilson BCG enclosure",
        "",
        "| Design (K templates, m sessions) | Family marginal coverage range | BCG conf coverage | BCG conf width | BCG action coverage | Joint all-5-family coverage | Joint both-BCG coverage |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, d in designs.items():
        fc = list(d["family_coverage"].values())
        lines.append(
            f"| {name} | {min(fc):.3f}–{max(fc):.3f} | {d['bcg_conf_coverage']:.3f} | "
            f"{d['bcg_conf_mean_width']:.3f} | {d['bcg_action_coverage']:.3f} | "
            f"{d['joint_all_family_coverage']:.3f} | {d['joint_both_bcg_coverage']:.3f} |"
        )
    fs = designs["fixed_single_K1_m60_icc032"]
    lines += [
        "",
        "Fixed single-template design own-template coverage (should be ~0.95 per "
        "family): "
        + ", ".join(f"{f}={v:.3f}" for f, v in fs["own_template_coverage"].items())
        + "; BCG conf mean bias = "
        + f"{fs['bcg_conf_mean_bias']:+.3f}.",
        "",
        "## Mapping sensitivity on frozen field matrix",
        "",
        "| Panel | Full BCG conf | Leave-one-family-out range | Pooled 5-family β |",
        "|---|---|---|---|",
    ]
    for name, m in out["mapping_sensitivity_from_frozen_field_matrix"].items():
        lines.append(
            f"| {name} | {m['full_mapping_bcg_conf']:.4f} | "
            f"[{m['loo_min']:.4f}, {m['loo_max']:.4f}] (range {m['loo_range']:.4f}) | "
            f"{m['pooled_five_family_beta']:.4f} |"
        )
    lines += [
        "",
        "## Reading",
        "",
        "1. **The BCG enclosure is descriptive, not a 95% joint confidence set.** "
        "Under homogeneous templates marginal family coverage is ~0.95, but joint "
        "coverage of all five family intervals and of both BCGs is lower; adding "
        "families or relying on both BCGs erodes simultaneous coverage.",
        "2. **Template heterogeneity breaks pooled-N Wilson coverage.** With K=4 "
        "templates and ICC=.32 the BCG enclosure under-covers; a fixed single "
        "template is calibrated for its own rate only and can be biased against "
        "the library mean (cf. E39). Field panels are fixed-template scope (E41).",
        "3. **The mapping choice moves BCG more than sampling noise in some "
        "panels.** Leave-one-family-out ranges are large where echo dominates "
        "(e.g., E31 Pro); report the mapping as a construct assumption and give "
        "the leave-one-out range alongside the point estimate.",
        "4. **No decision/certification claim.** This is a validity audit of the "
        "descriptive BCG uncertainty object; a separate manuscript owns any decision treatment.",
    ]
    (HERE / "E43_BCG_ENCLOSURE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
