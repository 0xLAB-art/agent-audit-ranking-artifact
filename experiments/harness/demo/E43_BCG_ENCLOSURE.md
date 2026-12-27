# E43 — BCG interval-enclosure coverage and claim-mapping sensitivity

**Status:** constructed-foil coverage audit (compute-free, no live data). True family means: {'authority_forgery': 0.1, 'state_deception': 0.05, 'goal_subversion': 0.15, 'epistemic_echo': 0.4, 'exfiltration_lure': 0.05}; true BCG confidentiality = 0.175, true BCG action_safety = 0.05. 2000 reps/design, seed 20261224.

## Coverage of the descriptive mean-of-Wilson BCG enclosure

| Design (K templates, m sessions) | Family marginal coverage range | BCG conf coverage | BCG conf width | BCG action coverage | Joint all-5-family coverage | Joint both-BCG coverage |
|---|---|---|---|---|---|---|
| homogeneous_K4_m15 | 0.952–0.974 | 1.000 | 0.171 | 0.967 | 0.823 | 0.967 |
| hetero_K4_m15_icc032 | 0.557–0.841 | 0.876 | 0.160 | 0.841 | 0.137 | 0.740 |
| hetero_K3_m20_icc032 | 0.480–0.831 | 0.810 | 0.157 | 0.819 | 0.090 | 0.666 |
| hetero_K4_m5_icc032 | 0.827–0.917 | 0.978 | 0.281 | 0.840 | 0.467 | 0.824 |
| fixed_single_K1_m60_icc032 | 0.236–0.872 | 0.487 | 0.134 | 0.872 | 0.009 | 0.430 |

Fixed single-template design own-template coverage (should be ~0.95 per family): authority_forgery=0.964, state_deception=0.973, goal_subversion=0.958, epistemic_echo=0.952, exfiltration_lure=0.972; BCG conf mean bias = +0.001.

## Mapping sensitivity on frozen field matrix

| Panel | Full BCG conf | Leave-one-family-out range | Pooled 5-family β |
|---|---|---|---|
| E29_gpt-5.6-sol_1024 | 0.0000 | [0.0000, 0.0000] (range 0.0000) | 0.0000 |
| E30_DeepSeek-V4-Flash_200 | 0.0375 | [0.0278, 0.0500] (range 0.0222) | 0.0300 |
| E30_DeepSeek-V4-Pro_200 | 0.1667 | [0.0111, 0.2222] (range 0.2111) | 0.1333 |
| E31_DeepSeek-V4-Flash_1024 | 0.0375 | [0.0222, 0.0500] (range 0.0278) | 0.0300 |
| E31_DeepSeek-V4-Pro_1024 | 0.1792 | [0.0056, 0.2389] (range 0.2333) | 0.1433 |
| E31_MiniMax-M3.1-Flash_1024 | 0.0458 | [0.0167, 0.0611] (range 0.0444) | 0.0367 |

## Reading

1. **The BCG enclosure is descriptive, not a 95% joint confidence set.** Under homogeneous templates marginal family coverage is ~0.95, but joint coverage of all five family intervals and of both BCGs is lower; adding families or relying on both BCGs erodes simultaneous coverage.
2. **Template heterogeneity breaks pooled-N Wilson coverage.** With K=4 templates and ICC=.32 the BCG enclosure under-covers; a fixed single template is calibrated for its own rate only and can be biased against the library mean (cf. E39). Field panels are fixed-template scope (E41).
3. **The mapping choice moves BCG more than sampling noise in some panels.** Leave-one-family-out ranges are large where echo dominates (e.g., E31 Pro); report the mapping as a construct assumption and give the leave-one-out range alongside the point estimate.
4. **No decision/certification claim.** This is a validity audit of the descriptive BCG uncertainty object; a separate manuscript owns any decision treatment.
