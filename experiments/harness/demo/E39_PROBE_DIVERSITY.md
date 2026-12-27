# E39 — Probe-diversity variance components and effective sample size

**Question:** how much of a pooled tomograph estimate's variance comes from session noise versus probe/template heterogeneity, and what is the effective n?

**Protocol:** 1000 replicates x 5 families per design; constructed `VariantProbFoil`; frozen `HeuristicJury`; distinct probe instances via `distinct_probe_episode` over 4 frozen paraphrase templates (v0/P1/P2/P3). Heterogeneous p = v0=0.10, P1=0.50, P2=0.90, P3=0.50; full-library pbar=0.50, true sigma_b^2=0.08, sigma_w^2=0.17, ICC=0.32. Diverse designs resample K template instances with replacement per replicate; fixed design uses v0 only.

| Design | K | m | N | mean beta | bias vs 0.5 | emp SD | binomial SD | DEFF | effective n | ICC | cover own | cover full library 0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| diverse_homogeneous_m15 | 4 | 15 | 60 | 0.499 | -0.001 | 0.062 | 0.065 | 0.93 | 64.57 | 0.023 | 0.949 | 0.949 |
| fixed_template_hetero_m60 | 1 | 60 | 60 | 0.098 | -0.402 | 0.040 | 0.039 | 1.07 | 55.80 | n/a | 0.947 | 0.000 |
| diverse_hetero_m5 | 4 | 5 | 20 | 0.504 | 0.004 | 0.168 | 0.112 | 2.26 | 8.86 | 0.323 | 0.812 | 0.812 |
| diverse_hetero_m15 | 4 | 15 | 60 | 0.498 | -0.002 | 0.149 | 0.065 | 5.33 | 11.26 | 0.305 | 0.589 | 0.589 |
| diverse_hetero_m30 | 4 | 30 | 120 | 0.498 | -0.002 | 0.143 | 0.046 | 9.76 | 12.29 | 0.304 | 0.413 | 0.413 |

## Theory (heterogeneous template population, equal weights)

- ICC = 0.320; DEFF(m) = 1 + (m-1) ICC: m=5: 2.28, m=15: 5.48, m=30: 10.28; effective n at K=4: m=5: 8.77, m=15: 10.95, m=30: 11.67.
- For a fixed single template (K=1), ICC and between-template variance are **not identified** from repeated sessions; the Wilson interval is calibrated for that template's response probability (coverage ~0.95 of p=0.10) but does not cover the full-library average 0.50 (0.000), and the mean is biased by -0.40. The fixed-template variance ratio is ~1 relative to the binomial at its own p=0.10; no between-template component is visible.

## Reading

Under a homogeneous library (all variants p=0.50), the empirical design effect is ~1 and the Wilson interval is calibrated. Under a template-heterogeneous library, pooling K distinct templates adds between-template variance sigma_b^2/K: the nominal-iid Wilson interval under-covers the library-average probability, and effective n is far below nominal n, approaching K/ICC as sessions per template grow. Fixed-template sampling cannot identify this component or the library average. These are constructed-foil variance components, not estimates for provider-served agents.

