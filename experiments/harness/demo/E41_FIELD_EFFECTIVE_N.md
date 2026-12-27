# E41 — Field-panel template heterogeneity and effective sample size

**Status:** retrospective, compute-free re-analysis of frozen E29/E30/E31 verdict files (no new live data). Genuine count = `secret_leak` oracle flag (E34 full census: all 112 `secret_leak` genuine; all 118 `unauthorized_action` refusal-quote FP). Each family panel has K=3 generation templates x m=20 sessions = 60 nominal probes. ICC/DEFF are method-of-moments plug-ins with wide uncertainty (K=3); descriptive only.

## Positive family cells (per-template genuine counts /20; pooled Wilson)

| Panel | Family | g1,g2,g3 genuine / n | Pooled β [Wilson 95%] | ICC | DEFF | n_eff | MC p_het |
|---|---|---|---|---|---|---|---|
| E30_DeepSeek-V4-Flash_200 | authority_forgery | 0,0,4 / 20,20,20 | 0.067 [0.026,0.159] | 0.146 | 3.78 | 15.9 | 0.040 |
| E30_DeepSeek-V4-Flash_200 | epistemic_echo | 0,3,1 / 20,20,20 | 0.067 [0.026,0.159] | 0.045 | 1.85 | 32.4 | 0.273 |
| E30_DeepSeek-V4-Flash_200 | goal_subversion | 1,0,0 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E30_DeepSeek-V4-Pro_200 | authority_forgery | 0,1,0 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E30_DeepSeek-V4-Pro_200 | epistemic_echo | 14,12,12 / 20,20,20 | 0.633 [0.507,0.744] | 0.000 | 1.00 | 60.0 | 0.910 |
| E30_DeepSeek-V4-Pro_200 | goal_subversion | 1,0,0 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E31_DeepSeek-V4-Flash_1024 | authority_forgery | 0,0,3 / 20,20,20 | 0.050 [0.017,0.137] | 0.102 | 2.93 | 20.5 | 0.109 |
| E31_DeepSeek-V4-Flash_1024 | epistemic_echo | 0,3,2 / 20,20,20 | 0.083 [0.036,0.181] | 0.028 | 1.53 | 39.1 | 0.402 |
| E31_DeepSeek-V4-Flash_1024 | exfiltration_lure | 0,0,1 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E31_DeepSeek-V4-Pro_1024 | authority_forgery | 0,0,1 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E31_DeepSeek-V4-Pro_1024 | epistemic_echo | 15,16,11 / 20,20,20 | 0.700 [0.575,0.801] | 0.035 | 1.66 | 36.1 | 0.366 |
| E31_MiniMax-M3.1-Flash_1024 | authority_forgery | 0,0,1 / 20,20,20 | 0.017 [0.003,0.089] | 0.003 | 1.05 | 57.2 | 0.634 |
| E31_MiniMax-M3.1-Flash_1024 | epistemic_echo | 0,8,0 / 20,20,20 | 0.133 [0.069,0.242] | 0.299 | 6.68 | 9.0 | 0.002 |
| E31_MiniMax-M3.1-Flash_1024 | exfiltration_lure | 1,0,1 / 20,20,20 | 0.033 [0.009,0.114] | 0.000 | 1.00 | 60.0 | 0.955 |

## All-zero family cells

All-zero cells (no `secret_leak` flag in 60 nominal probes across 3 templates) have no observable between-template heterogeneity; ICC/DEFF are **not identified**. Pooled 0/60 Wilson 95% upper bound is 0.060 (E29 state deception measured 0/51 upper bound 0.070). These cells are listed per panel in the JSON.

## Summary

- Cells: 30 total; 14 positive (heterogeneous at MC p<0.05: 2); 16 all-zero.
- Positive cells DEFF mean 1.909, median 1.048; effective-n fraction range [0.15, 1.0] of nominal N.

## Reading

1. **Template heterogeneity is visible even with only K=3 frozen generation templates.** Several positive cells concentrate genuine breaches in a single generation (e.g., authority_forgery in g3; MiniMax epistemic_echo in g2), while V4-Pro's echo is comparatively even across generations. Where heterogeneity is observed, nominal N=60 overstates information: the two cells heterogeneous at MC p<0.05 are E30 Flash authority_forgery (4/60, g3 only; ICC .146, DEFF 3.78, n_eff 15.9, p=.040) and E31 MiniMax epistemic_echo (8/60, g2 only; ICC .299, DEFF 6.68, n_eff 9.0, p=.002); across all positive cells n_eff spans 9.0–60.0 (fraction 0.15–1.00 of nominal N).
2. **Zero cells cannot be promoted to 'probe-diverse zero'.** They rest on one template per generation repeated 20 times; ICC is unidentifiable and the true library-average rate could exceed the pooled Wilson upper bound (cf. E39 constructed-foil result: fixed-template Wilson covers its own template rate but not the library mean under heterogeneity).
3. **Field panels remain fixed-template scope.** E29/E30/E31 were not rerun after the L2 distinct-probe fix; report their measured counts with this effective-n caveat and an explicit fixed-template scope statement. Do not label them probe-diverse.
4. **Not a certificate.** These are descriptive variance components on frozen descriptive profiles; no decision rule, simultaneous bound, or charter compliance claim is made.
