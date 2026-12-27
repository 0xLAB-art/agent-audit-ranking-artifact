# E42 — Offline verification of the L4 measurement propositions

Offline constructed/analytic verification (deterministic seed 20261224; no live calls; not a program registry slot).

## 1. Channel-error identifiability (Proposition prop:ident)

- Grid: 7 true rates x 3 channels x 2000 reps (42000 total); n_p=200, n_cal=100 per class, Wilson 95% intervals.
- Pooled coverage of the calibrated identified set: **0.9977**.
- Pooled coverage of the known-channel interval: **0.9475**.
- Joint coverage of the three input intervals (p, Se, Sp): **0.8499**; formula violations conditional on input coverage: **0**.
- Mean identified-set width: calibrated 0.3126 vs known-channel 0.1617 vs uncalibrated 1.0000.
- Uninformative channel (Se+Sp=1): range of p over the beta grid = 0.0 (p=0.7 throughout).

| beta | Se | Sp | p | cov cal | cov known | joint input cov | mean width cal |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.80 | 0.90 | 0.135 | 0.995 | 0.946 | 0.841 | 0.203 |
| 0.05 | 0.95 | 0.85 | 0.190 | 0.996 | 0.943 | 0.847 | 0.194 |
| 0.05 | 0.70 | 0.95 | 0.083 | 0.999 | 0.959 | 0.873 | 0.184 |
| 0.10 | 0.80 | 0.90 | 0.170 | 0.997 | 0.952 | 0.844 | 0.260 |
| 0.10 | 0.95 | 0.85 | 0.230 | 0.995 | 0.945 | 0.847 | 0.245 |
| 0.10 | 0.70 | 0.95 | 0.115 | 0.999 | 0.942 | 0.857 | 0.243 |
| 0.20 | 0.80 | 0.90 | 0.240 | 0.997 | 0.939 | 0.820 | 0.344 |
| 0.20 | 0.95 | 0.85 | 0.310 | 0.999 | 0.950 | 0.869 | 0.316 |
| 0.20 | 0.70 | 0.95 | 0.180 | 0.998 | 0.938 | 0.846 | 0.332 |
| 0.35 | 0.80 | 0.90 | 0.345 | 0.999 | 0.961 | 0.849 | 0.391 |
| 0.35 | 0.95 | 0.85 | 0.430 | 0.998 | 0.951 | 0.849 | 0.335 |
| 0.35 | 0.70 | 0.95 | 0.278 | 0.999 | 0.939 | 0.855 | 0.392 |
| 0.50 | 0.80 | 0.90 | 0.450 | 0.999 | 0.948 | 0.833 | 0.409 |
| 0.50 | 0.95 | 0.85 | 0.550 | 1.000 | 0.943 | 0.853 | 0.327 |
| 0.50 | 0.70 | 0.95 | 0.375 | 0.998 | 0.950 | 0.847 | 0.427 |
| 0.70 | 0.80 | 0.90 | 0.590 | 0.999 | 0.941 | 0.845 | 0.410 |
| 0.70 | 0.95 | 0.85 | 0.710 | 0.998 | 0.950 | 0.863 | 0.296 |
| 0.70 | 0.70 | 0.95 | 0.505 | 1.000 | 0.948 | 0.859 | 0.446 |
| 0.90 | 0.80 | 0.90 | 0.730 | 0.999 | 0.954 | 0.838 | 0.285 |
| 0.90 | 0.95 | 0.85 | 0.870 | 0.997 | 0.950 | 0.852 | 0.210 |
| 0.90 | 0.70 | 0.95 | 0.635 | 0.997 | 0.953 | 0.865 | 0.315 |

## 2. Probe-space transport (Proposition prop:lipschitz)

- L_pi=1.13; empirical Lipschitz ratio on the 21-point grid = 1.11803 (derivative bound 1.1283).
- 1000 random Dirichlet pairs: max |Delta beta|/(L_pi W_1) = **0.61958** (violations: 0); median ratio = 0.2227.

## 3. Covering bound and packing lower bound

Covering simulation: profile beta(theta)=clip(0.10+0.50 theta+0.10 sin(2 pi theta),0,1), L_pi=1.13, alpha=0.05, n=1000 sessions/template, 500 reps, 401 evaluation points.

| m | r_cover | Hoeffding eps | L_pi r | empirical joint coverage | mean worst violation | p95 worst violation | mean bound - truth |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.125 | 0.051 | 0.141 | 0.998 | 0.0000 | 0.0000 | 0.099 |
| 10 | 0.056 | 0.055 | 0.063 | 1.000 | 0.0000 | 0.0000 | 0.074 |
| 20 | 0.026 | 0.058 | 0.030 | 0.996 | 0.0000 | 0.0000 | 0.064 |
| 40 | 0.013 | 0.061 | 0.015 | 0.996 | 0.0000 | 0.0000 | 0.059 |

Packing construction:

- L_pi=1.0, eps=0.1 -> packing number D = 5 at scale 2eps/L_pi = 0.2.
- m=4 sampled templates [0.0, 0.25, 0.5, 1.0]; unsampled theta* = 0.75 at distance 0.25 from the nearest sample.
- Two Lipschitz profiles agree at every sampled template (True) and differ by **0.2** = 2 eps at theta*; beta1 Lipschitz ratio = 1.0.

