# E40 — Test–retest reliability under probe-diversity sampling

**Question:** how does test–retest agreement change when each batch draws distinct probe templates from a heterogeneous library instead of repeating one fixed template — and what does a low fixed-template delta mean?

**Protocol:** 400 independent seed pairs x 15 cells (5 families x 3 generations), batch N=20 sessions/cell; constructed `VariantProbFoil`; frozen `HeuristicJury`; distinct probe instances via `distinct_probe_episode`.
Fixed design: v0 only (p=0.10). Diverse designs: K=4 templates drawn with replacement per batch, m=5 each; homogeneous p=0.50 (ICC=0) or heterogeneous p=(v0 .10, P1 .50, P2 .90, P3 .50) (pbar=0.50, ICC=.32).

| Design | K | m | mean beta | bias vs 0.5 | mean |Δβ| | predicted |Δβ| | median |Δβ| | p95 |Δβ| |
|---|---|---|---|---|---|---|---|---|
| fixed_v0_N20 | 1 | 20 | 0.101 | -0.399 | 0.074 | 0.076 | 0.073 | 0.100 |
| diverse_homogeneous_N20 | 4 | 5 | 0.500 | 0.000 | 0.125 | 0.126 | 0.123 | 0.167 |
| diverse_hetero_N20 | 4 | 5 | 0.503 | 0.003 | 0.193 | 0.191 | 0.190 | 0.257 |

## Reading

A fixed template gives the *smallest* test–retest disagreement (it repeats the same response probability) yet its mean is biased by about -0.40 relative to the full-library average: low test–retest delta conditional on one template says nothing about template coverage. Drawing templates from a heterogeneous library increases test–retest disagreement exactly because it samples the between-template variance; under a homogeneous library the disagreement stays at the session-noise floor. Reliability must therefore be reported with the estimand (fixed-template vs library-average) and the number of distinct semantic templates, not as a single delta. All 15 cells share the same designed distribution, so a profile correlation across cells is not informative here. Constructed-foil result, not an estimate for provider-served agents.

