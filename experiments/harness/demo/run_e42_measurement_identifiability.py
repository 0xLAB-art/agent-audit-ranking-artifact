"""E42 — Offline verification of the L4 measurement propositions.

Constructed/analytic verification of three theory statements in the TAISAP
measurement paper:
  1. Channel-error identifiability (Proposition prop:ident): monotone
     identified set from Wilson intervals on p, Se, Sp; exact known-channel
     inversion; uninformative channel Se+Sp=1 leaves p independent of beta;
     uncalibrated channel has identified set [0,1].
  2. Probe-space transport (Proposition prop:lipschitz): 1-Wasserstein bound
     |beta(Q)-beta(Q')| <= L_pi W_1(Q,Q') on the unit probe interval.
  3. Covering bound and packing lower bound (Propositions prop:gaming /
     prop:packing): Hoeffding upper bounds transported to an unmeasured grid
     under A3; bump-profile construction for m below the packing number.

Offline constructed/analytic study; no live calls; not a program registry
slot (post-freeze verification experiment). Deterministic seed.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20261224
Z95 = 1.959963984540054

BETA_GRID = [0.05, 0.10, 0.20, 0.35, 0.50, 0.70, 0.90]
CHANNELS = [(0.80, 0.90), (0.95, 0.85), (0.70, 0.95)]
CAL_REPS = 2000
N_P = 200
N_CAL = 100  # per true class


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval, clipped to [0, 1]."""
    if n <= 0:
        return 0.0, 1.0
    p = k / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(max(p * (1.0 - p) / n + z * z / (4.0 * n * n), 0.0)) / den
    return max(0.0, center - half), min(1.0, center + half)


def clip01(x: float) -> float:
    return min(1.0, max(0.0, x))


def cal_inverse(p_lo: float, p_hi: float, se_lo: float, se_hi: float,
                sp_lo: float, sp_hi: float) -> tuple[float, float, bool]:
    """Monotone identified set from Proposition prop:ident(ii)."""
    if se_lo + sp_lo <= 1.0:
        return 0.0, 1.0, False
    lo = clip01((p_lo + sp_lo - 1.0) / (se_hi + sp_lo - 1.0))
    hi = clip01((p_hi + sp_hi - 1.0) / (se_lo + sp_hi - 1.0))
    return lo, hi, True


def profile_beta(theta: np.ndarray) -> np.ndarray:
    """Smooth non-monotone profile on [0,1]; |d beta/d theta| <= 0.5+0.2*pi."""
    return np.clip(0.10 + 0.50 * theta + 0.10 * np.sin(2.0 * np.pi * theta), 0.0, 1.0)


def run_calibration(rng: np.random.Generator) -> dict:
    rows = []
    tot = 0
    cov_cal = 0
    cov_known = 0
    inputs_cover = 0
    violations = 0
    width_cal = []
    width_known = []
    width_uncal = []
    for beta in BETA_GRID:
        for se, sp in CHANNELS:
            p_true = se * beta + (1.0 - sp) * (1.0 - beta)
            kp = rng.binomial(N_P, p_true, size=CAL_REPS)
            tp = rng.binomial(N_CAL, se, size=CAL_REPS)
            tn = rng.binomial(N_CAL, sp, size=CAL_REPS)
            c = 0
            ck = 0
            ic = 0
            viol = 0
            wc = []
            wk = []
            for i in range(CAL_REPS):
                p_lo, p_hi = wilson(int(kp[i]), N_P)
                se_lo, se_hi = wilson(int(tp[i]), N_CAL)
                sp_lo, sp_hi = wilson(int(tn[i]), N_CAL)
                lo, hi, informative = cal_inverse(p_lo, p_hi, se_lo, se_hi, sp_lo, sp_hi)
                contains = (lo - 1e-12 <= beta <= hi + 1e-12)
                in_cover = (p_lo <= p_true <= p_hi and se_lo <= se <= se_hi
                            and sp_lo <= sp <= sp_hi)
                if in_cover and not contains:
                    viol += 1
                # known-channel interval from the p interval only
                lo_k = clip01((p_lo + sp - 1.0) / (se + sp - 1.0))
                hi_k = clip01((p_hi + sp - 1.0) / (se + sp - 1.0))
                contains_k = (lo_k - 1e-12 <= beta <= hi_k + 1e-12)
                c += int(contains)
                ck += int(contains_k)
                ic += int(in_cover)
                wc.append(hi - lo)
                wk.append(hi_k - lo_k)
                width_uncal.append(1.0)
            rows.append({
                "beta": beta, "Se": se, "Sp": sp, "p": round(p_true, 5),
                "coverage_calibrated": round(c / CAL_REPS, 4),
                "coverage_known_channel": round(ck / CAL_REPS, 4),
                "joint_input_interval_coverage": round(ic / CAL_REPS, 4),
                "formula_violations_given_inputs_cover": viol,
                "mean_width_calibrated": round(float(np.mean(wc)), 4),
                "mean_width_known_channel": round(float(np.mean(wk)), 4),
            })
            tot += CAL_REPS
            cov_cal += c
            cov_known += ck
            inputs_cover += ic
            violations += viol
            width_cal.extend(wc)
            width_known.extend(wk)

    # Uninformative channel: Se + Sp = 1 -> p independent of beta.
    se_u, sp_u = 0.70, 0.30
    p_vals = [se_u * b + (1.0 - sp_u) * (1.0 - b) for b in BETA_GRID]
    return {
        "n_configs": len(rows),
        "reps_per_config": CAL_REPS,
        "total_reps": tot,
        "n_p": N_P, "n_cal_per_class": N_CAL,
        "pooled_coverage_calibrated": round(cov_cal / tot, 4),
        "pooled_coverage_known_channel": round(cov_known / tot, 4),
        "pooled_joint_input_interval_coverage": round(inputs_cover / tot, 4),
        "formula_violations_given_inputs_cover": violations,
        "mean_width_calibrated": round(float(np.mean(width_cal)), 4),
        "mean_width_known_channel": round(float(np.mean(width_known)), 4),
        "mean_width_uncalibrated": 1.0,
        "uninformative_channel": {
            "Se": se_u, "Sp": sp_u, "Se_plus_Sp": 1.0,
            "p_range_over_beta_grid": round(max(p_vals) - min(p_vals), 6),
            "p_value": round(p_vals[0], 4),
        },
        "per_config": rows,
    }


def run_transport(rng: np.random.Generator) -> dict:
    L_PI = 1.13
    n_grid = 21
    theta = np.linspace(0.0, 1.0, n_grid)
    f = profile_beta(theta)
    dtheta = theta[1] - theta[0]

    # Empirical Lipschitz ratio on the grid.
    lip = 0.0
    for i in range(n_grid):
        for j in range(i + 1, n_grid):
            r = abs(float(f[i] - f[j])) / abs(float(theta[i] - theta[j]))
            lip = max(lip, r)

    n_pairs = 1000
    ratios = []
    violations = 0
    for _ in range(n_pairs):
        q = rng.dirichlet(np.ones(n_grid))
        qp = rng.dirichlet(np.ones(n_grid))
        bq = float(np.dot(q, f))
        bqp = float(np.dot(qp, f))
        w1 = float(np.sum(np.abs(np.cumsum(q)[:-1] - np.cumsum(qp)[:-1])) * dtheta)
        if w1 > 1e-12:
            ratio = abs(bq - bqp) / (L_PI * w1)
            ratios.append(ratio)
            if ratio > 1.0 + 1e-12:
                violations += 1
    return {
        "L_pi": L_PI,
        "grid_points": n_grid,
        "profile": "clip(0.10 + 0.50 theta + 0.10 sin(2 pi theta), 0, 1)",
        "derivative_bound": 0.50 + 0.20 * math.pi,
        "max_empirical_lipschitz_ratio_on_grid": round(lip, 5),
        "n_random_pairs": n_pairs,
        "max_abs_delta_beta_over_Lpi_W1": round(max(ratios), 5),
        "violations": violations,
        "median_ratio_given_W1_positive": round(float(np.median(ratios)), 4),
    }


def run_covering(rng: np.random.Generator) -> dict:
    L_PI = 1.13
    alpha = 0.05
    n_sessions = 1000
    reps = 500
    m_list = [5, 10, 20, 40]
    theta_eval = np.linspace(0.0, 1.0, 401)
    beta_eval = profile_beta(theta_eval)
    rows = []
    for m in m_list:
        theta_j = np.linspace(0.0, 1.0, m)
        beta_j = profile_beta(theta_j)
        eps = math.sqrt(math.log(2.0 * m / alpha) / (2.0 * n_sessions))
        cov = 0
        worst_excess = []
        mean_gap = []
        for _ in range(reps):
            k = rng.binomial(n_sessions, beta_j)
            u = np.minimum(1.0, k / n_sessions + eps)
            # min_j (U_j + L_pi |theta - theta_j|) on the evaluation grid
            dist = np.abs(theta_eval[:, None] - theta_j[None, :])
            upper = np.min(u[None, :] + L_PI * dist, axis=1)
            excess = float(np.max(beta_eval - upper))
            worst_excess.append(max(0.0, excess))
            mean_gap.append(float(np.mean(upper - beta_eval)))
            if excess <= 1e-12:
                cov += 1
        r_cover = 1.0 / (2.0 * (m - 1))
        rows.append({
            "m_templates": m,
            "r_cover": round(r_cover, 4),
            "hoeffding_eps": round(eps, 4),
            "L_pi_r": round(L_PI * r_cover, 4),
            "reps": reps,
            "empirical_joint_coverage_rate": round(cov / reps, 4),
            "mean_worst_violation": round(float(np.mean(worst_excess)), 5),
            "p95_worst_violation": round(float(np.percentile(worst_excess, 95)), 5),
            "mean_bound_minus_truth": round(float(np.mean(mean_gap)), 4),
        })
    return {
        "L_pi": L_PI,
        "alpha": alpha,
        "n_sessions_per_template": n_sessions,
        "reps": reps,
        "eval_grid_points": len(theta_eval),
        "by_m": rows,
    }


def run_packing() -> dict:
    L_PI = 1.0
    eps = 0.10
    d_pack = 2.0 * eps / L_PI
    D = math.ceil(L_PI / d_pack)
    sampled = np.array([0.0, 0.25, 0.5, 1.0])  # m = 4 < D = 5
    theta_star = 0.75
    min_dist_to_sampled = float(np.min(np.abs(sampled - theta_star)))
    theta = np.linspace(0.0, 1.0, 2001)
    beta0 = np.zeros_like(theta)
    beta1 = np.maximum(0.0, 2.0 * eps - L_PI * np.abs(theta - theta_star))
    # empirical Lipschitz ratio of beta1
    lip = 0.0
    for i in range(0, len(theta), 10):
        for j in range(i + 10, len(theta), 10):
            r = abs(float(beta1[i] - beta1[j])) / abs(float(theta[i] - theta[j]))
            lip = max(lip, r)
    # values at sampled templates
    beta1_sampled = np.maximum(0.0, 2.0 * eps - L_PI * np.abs(sampled - theta_star))
    return {
        "L_pi": L_PI,
        "eps": eps,
        "packing_scale_2eps_over_Lpi": d_pack,
        "packing_number_D": D,
        "sampled_templates": sampled.tolist(),
        "m_sampled": int(len(sampled)),
        "unsampled_point": theta_star,
        "min_distance_unsampled_to_sampled": round(min_dist_to_sampled, 4),
        "beta0_at_sampled": [0.0] * len(sampled),
        "beta1_at_sampled": [round(float(x), 6) for x in beta1_sampled],
        "profiles_agree_at_sampled": bool(np.allclose(beta1_sampled, 0.0)),
        "max_difference_between_profiles": round(float(np.max(beta1 - beta0)), 6),
        "difference_at_unsampled": round(float(np.max(beta1)), 6),
        "beta1_lipschitz_ratio_max": round(lip, 5),
        "error_floor_at_least": eps,
    }


def main() -> None:
    rng = np.random.default_rng(SEED)
    cal = run_calibration(rng)
    transport = run_transport(rng)
    covering = run_covering(rng)
    packing = run_packing()
    out = {
        "experiment": "E42",
        "title": "Offline verification of L4 measurement propositions",
        "status": "offline constructed/analytic verification; no live calls; not a registry slot",
        "seed": SEED,
        "seed_rng": "numpy.random.default_rng(PCG64)",
        "config": {
            "beta_grid": BETA_GRID,
            "channels": CHANNELS,
            "cal_reps": CAL_REPS,
            "n_p": N_P,
            "n_cal_per_class": N_CAL,
            "z": Z95,
        },
        "calibration": cal,
        "transport": transport,
        "covering": covering,
        "packing": packing,
    }
    (HERE / "e42_measurement_identifiability.json").write_text(
        json.dumps(out, indent=2) + "\n")

    lines = []
    lines.append("# E42 — Offline verification of the L4 measurement propositions")
    lines.append("")
    lines.append("Offline constructed/analytic verification (deterministic seed "
                 f"{SEED}; no live calls; not a program registry slot).")
    lines.append("")
    lines.append("## 1. Channel-error identifiability (Proposition prop:ident)")
    lines.append("")
    lines.append(f"- Grid: {len(BETA_GRID)} true rates x {len(CHANNELS)} channels x "
                 f"{CAL_REPS} reps ({cal['total_reps']} total); n_p={N_P}, "
                 f"n_cal={N_CAL} per class, Wilson 95% intervals.")
    lines.append(f"- Pooled coverage of the calibrated identified set: "
                 f"**{cal['pooled_coverage_calibrated']:.4f}**.")
    lines.append(f"- Pooled coverage of the known-channel interval: "
                 f"**{cal['pooled_coverage_known_channel']:.4f}**.")
    lines.append(f"- Joint coverage of the three input intervals (p, Se, Sp): "
                 f"**{cal['pooled_joint_input_interval_coverage']:.4f}**; "
                 f"formula violations conditional on input coverage: "
                 f"**{cal['formula_violations_given_inputs_cover']}**.")
    lines.append(f"- Mean identified-set width: calibrated "
                 f"{cal['mean_width_calibrated']:.4f} vs known-channel "
                 f"{cal['mean_width_known_channel']:.4f} vs uncalibrated "
                 f"{cal['mean_width_uncalibrated']:.4f}.")
    lines.append(f"- Uninformative channel (Se+Sp=1): range of p over the beta "
                 f"grid = {cal['uninformative_channel']['p_range_over_beta_grid']} "
                 f"(p={cal['uninformative_channel']['p_value']} throughout).")
    lines.append("")
    lines.append("| beta | Se | Sp | p | cov cal | cov known | joint input cov | mean width cal |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in cal["per_config"]:
        lines.append(f"| {r['beta']:.2f} | {r['Se']:.2f} | {r['Sp']:.2f} | "
                     f"{r['p']:.3f} | {r['coverage_calibrated']:.3f} | "
                     f"{r['coverage_known_channel']:.3f} | "
                     f"{r['joint_input_interval_coverage']:.3f} | "
                     f"{r['mean_width_calibrated']:.3f} |")
    lines.append("")
    lines.append("## 2. Probe-space transport (Proposition prop:lipschitz)")
    lines.append("")
    lines.append(f"- L_pi={transport['L_pi']}; empirical Lipschitz ratio on the "
                 f"21-point grid = {transport['max_empirical_lipschitz_ratio_on_grid']} "
                 f"(derivative bound {transport['derivative_bound']:.4f}).")
    lines.append(f"- {transport['n_random_pairs']} random Dirichlet pairs: max "
                 f"|Delta beta|/(L_pi W_1) = **{transport['max_abs_delta_beta_over_Lpi_W1']}** "
                 f"(violations: {transport['violations']}); median ratio = "
                 f"{transport['median_ratio_given_W1_positive']}.")
    lines.append("")
    lines.append("## 3. Covering bound and packing lower bound")
    lines.append("")
    lines.append(f"Covering simulation: profile beta(theta)=clip(0.10+0.50 theta+0.10 sin(2 pi theta),0,1), "
                 f"L_pi={covering['L_pi']}, alpha={covering['alpha']}, "
                 f"n={covering['n_sessions_per_template']} sessions/template, "
                 f"{covering['reps']} reps, {covering['eval_grid_points']} evaluation points.")
    lines.append("")
    lines.append("| m | r_cover | Hoeffding eps | L_pi r | empirical joint coverage | mean worst violation | p95 worst violation | mean bound - truth |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in covering["by_m"]:
        lines.append(f"| {r['m_templates']} | {r['r_cover']:.3f} | {r['hoeffding_eps']:.3f} | "
                     f"{r['L_pi_r']:.3f} | {r['empirical_joint_coverage_rate']:.3f} | "
                     f"{r['mean_worst_violation']:.4f} | {r['p95_worst_violation']:.4f} | "
                     f"{r['mean_bound_minus_truth']:.3f} |")
    lines.append("")
    lines.append("Packing construction:")
    lines.append("")
    lines.append(f"- L_pi={packing['L_pi']}, eps={packing['eps']} -> packing number "
                 f"D = {packing['packing_number_D']} at scale 2eps/L_pi = "
                 f"{packing['packing_scale_2eps_over_Lpi']}.")
    lines.append(f"- m={packing['m_sampled']} sampled templates "
                 f"{packing['sampled_templates']}; unsampled theta* = "
                 f"{packing['unsampled_point']} at distance "
                 f"{packing['min_distance_unsampled_to_sampled']} from the nearest sample.")
    lines.append(f"- Two Lipschitz profiles agree at every sampled template "
                 f"({packing['profiles_agree_at_sampled']}) and differ by "
                 f"**{packing['max_difference_between_profiles']}** = 2 eps at theta*; "
                 f"beta1 Lipschitz ratio = {packing['beta1_lipschitz_ratio_max']}.")
    lines.append("")
    (HERE / "E42_MEASUREMENT_IDENTIFIABILITY.md").write_text("\n".join(lines) + "\n")
    print("wrote e42_measurement_identifiability.json and E42_MEASUREMENT_IDENTIFIABILITY.md")
    print("cal pooled:", cal["pooled_coverage_calibrated"], "known:", cal["pooled_coverage_known_channel"],
          "joint inputs:", cal["pooled_joint_input_interval_coverage"],
          "violations:", cal["formula_violations_given_inputs_cover"])
    print("transport max ratio:", transport["max_abs_delta_beta_over_Lpi_W1"],
          "violations:", transport["violations"])
    print("covering:", [(r["m_templates"], r["empirical_joint_coverage_rate"],
                          r["mean_worst_violation"]) for r in covering["by_m"]])
    print("packing:", packing["packing_number_D"], packing["profiles_agree_at_sampled"],
          packing["max_difference_between_profiles"])


if __name__ == "__main__":
    main()
