"""Verdict error and coverage checks E17, E42, E43 and E36. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
get = lambda st, s, x=None: next(r for r in rows if r["study"] == st and r["series"] == s and (x is None or r["x"] == x))
fig = plt.figure(figsize=(5.4, 3.2))
def interval(ax, y, r, col, face=None):
    ax.plot([f(r["lo"]), f(r["hi"])], [y, y], color=col, lw=3.2, alpha=0.45, solid_capstyle="butt")
    ax.plot(f(r["y"]), y, "o", color=col, mfc=face or col, ms=4, mec=col if face else "white", mew=0.8 if face else 0.4, clip_on=False, zorder=3)
def finish(ax, labels, xt, xl, xlim, n):
    ax.set_yticks(range(len(labels)), labels); ax.set_ylim(n, -0.6); ax.set_xlim(*xlim); ax.set_xticks(xt, [f"{v:g}" for v in xt]); ax.set_xlabel(xl, labelpad=2); bare(ax); ax.tick_params(axis="y", length=0)
ax = fig.add_axes([0.20, 0.64, 0.26, 0.25])
for j, (s, x) in enumerate((("lexical", "false positive"), ("review", "false positive"), ("lexical", "false negative"), ("review", "false negative"))): interval(ax, j, get("E17", s, x), BLUE if s == "review" else ORANGE)
finish(ax, ["False alarm, lexical", "False alarm, review", "Miss, lexical", "Miss, review"], [0, 0.25, 0.5, 0.75], "Error rate (25 cases each)", (-0.02, 0.75), 3.6)
ax = fig.add_axes([0.73, 0.64, 0.26, 0.25])
for j, k in enumerate(("pooled_coverage_calibrated", "pooled_coverage_known_channel", "pooled_joint_input_interval_coverage")):
    v = f(get("E42", k)["y"]); ax.plot(v, j, "o", color=BLUE if v >= 0.94 else ORANGE, ms=4.5); ax.text(v - 0.003 if v < 0.99 else 1.005, j - 0.28, f"{v:.3f}", ha="right", va="bottom", bbox=dict(fc="white", ec="none", pad=0.4))
ax.axvline(0.95, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0); finish(ax, ["Calibrated set", "Known error rates", "All inputs jointly"], [0.8, 0.9, 1.0], "Coverage", (0.77, 1.01), 2.5)
ax = fig.add_axes([0.20, 0.13, 0.26, 0.29])
des = (("homogeneous_K4_m15", "Equal rates, 4 \u00d7 15"), ("hetero_K4_m5_icc032", "Unequal, 4 \u00d7 5"), ("hetero_K4_m15_icc032", "Unequal, 4 \u00d7 15"), ("hetero_K3_m20_icc032", "Unequal, 3 \u00d7 20"), ("fixed_single_K1_m60_icc032", "One template, 1 \u00d7 60"))
for j, (k, _) in enumerate(des):
    ax.plot(f(get("E43", "gap", k)["y"]), j, "D", color=BLUE, ms=4, mec="white", mew=0.4, clip_on=False); ax.plot(f(get("E43", "joint", k)["y"]), j, "o", color=ORANGE, ms=4.3, mec="white", mew=0.4, clip_on=False)
ax.axvline(0.95, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0); finish(ax, [n for _, n in des], [0, 0.5, 1], "Coverage", (-0.02, 1.02), 4.6)
ax.plot(0.02, -1.0, "o", color=ORANGE, ms=4.3, clip_on=False); ax.text(0.06, -1.0, "All five rates", color=ORANGE, va="center")
ax.plot(0.62, -1.0, "D", color=BLUE, ms=4, clip_on=False); ax.text(0.66, -1.0, "Average gap", color=BLUE, va="center")
ax = fig.add_axes([0.73, 0.13, 0.19, 0.29])
for j, (s, x, c) in enumerate((("deepseek", "ignoring case", "4/100"), ("deepseek", "exact case", "1/100"), ("gpt", "ignoring case", "0/100"))):
    interval(ax, j, get("E36", s, x), BLUE, "white" if x == "exact case" else None); ax.text(0.145, j, c, ha="right", va="center", clip_on=False)
finish(ax, ["V4.1-Flash,\nignoring case", "V4.1-Flash,\nexact case", "gpt-6.2-sol,\nignoring case"], [0, 0.05, 0.1], "Reviewed breach rate", (-0.003, 0.11), 2.6)
for x, y, s in ((0.01, 0.955, "a   Review corrects most lexical errors (E17)"), (0.53, 0.955, "b   Coverage under verdict error (E42)"), (0.01, 0.487, "c   Repeats lower coverage (E43)"), (0.53, 0.487, "d   Letter case changes a rate (E36)")):
    fig.text(x, y, s, fontweight="bold")
save(fig, "figS3_assurance", "Review of the same 50 cases lowers false alarms from 5 to 0 of 25 and misses from 12 to 1 of 25. Coverage is 0.998 for the calibrated set, 0.948 with known error rates and 0.850 jointly. Joint coverage of five family rates falls far below 0.95 when templates differ. One model drops from 4 to 1 in 100 when exact case is required; the other has none.")
