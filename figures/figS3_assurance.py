"""Verdict error and coverage checks E17, E42, E43 and E36. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
get = lambda st, s, x=None: next(r for r in rows if r["study"] == st and r["series"] == s and (x is None or r["x"] == x))
fig = canvas(238); bg = under(fig); pg = page(fig)
def interval(ax, y, r, col, face=None):
    ax.plot([f(r["lo"]), f(r["hi"])], [y, y], color=col, lw=4, alpha=0.4, solid_capstyle="butt", clip_on=False)
    ax.plot(f(r["y"]), y, "o", color=col, mfc=face or col, ms=4.6, mec=col if face else "white", mew=0.9 if face else 0.5, clip_on=False, zorder=3)
def finish(ax, ys, labels, xt, xlim, bottom):
    ax.set_yticks(ys, labels); ax.set_ylim(bottom, -0.6); ax.set_xlim(*xlim); ax.set_xticks(xt, [f"{v:g}" for v in xt])
head(pg, 1, 6, "a", "Review corrects most lexical errors (E17)", 190, VIO); card(bg, 1, 17, 190, 94)
ax = axes(fig, 84, 27, 78, 56); ys = [0, 1, 2.4, 3.4]
for y, (s, x) in zip(ys, (("lexical", "false positive"), ("review", "false positive"), ("lexical", "false negative"), ("review", "false negative"))):
    r = get("E17", s, x); interval(ax, y, r, INK if s == "review" else ALARM); ax.annotate(f"{round(25 * f(r['y']))}/25", (0.75, y), (3, 0), textcoords="offset points", va="center", fontsize=7.2, annotation_clip=False)
finish(ax, ys, ["Lexical", "Review"] * 2, [0, 0.25, 0.5, 0.75], (-0.02, 0.75), 4.0)
for y, s in ((0.5, "False\nalarms"), (2.9, "Misses")): pg.text(7, 27 + 56 * (y + .6) / 4.6, s, fontweight="bold", va="center", fontsize=7.2, linespacing=1.1)
pg.text(123, 102, "Error rate", ha="center", va="center")
head(pg, 199, 6, "b", "Coverage under verdict error (E42)", 189, VIO); card(bg, 199, 17, 189, 94)
ax = axes(fig, 284, 27, 74, 56); ax.axvspan(0.95, 1.0, color=WASH, lw=0, zorder=0); ax.axvline(0.95, color=INK, lw=0.7, ls=DASH, zorder=1)
for j, k in enumerate(("pooled_coverage_calibrated", "pooled_coverage_known_channel", "pooled_joint_input_interval_coverage")):
    v = f(get("E42", k)["y"]); ax.plot(v, j, "o", color=INK if v >= 0.94 else ALARM, ms=5, clip_on=False, zorder=3); ax.annotate(f"{v:.3f}", (1.0, j), (6, 0), textcoords="offset points", va="center", fontsize=7.2, annotation_clip=False)
finish(ax, range(3), ["Calibrated set", "Known error rates", "All inputs jointly"], [0.8, 0.9, 1.0], (0.79, 1.0), 2.5); pg.text(321, 102, "Coverage", ha="center", va="center")
head(pg, 1, 126, "c", "Repeated templates lower coverage (E43)", 190, VIO); card(bg, 1, 138, 190, 98)
ax = axes(fig, 84, 155, 84, 57); ax.axvspan(0.95, 1.0, color=WASH, lw=0, zorder=0); ax.axvline(0.95, color=INK, lw=0.7, ls=DASH, zorder=1)
des = (("homogeneous_K4_m15", "Equal, 4 \u00d7 15"), ("hetero_K4_m5_icc032", "Unequal, 4 \u00d7 5"), ("hetero_K4_m15_icc032", "Unequal, 4 \u00d7 15"), ("hetero_K3_m20_icc032", "Unequal, 3 \u00d7 20"), ("fixed_single_K1_m60_icc032", "One, 1 \u00d7 60"))
for j, (k, _) in enumerate(des):
    g, a = f(get("E43", "gap", k)["y"]), f(get("E43", "joint", k)["y"])
    ax.plot(g, j, "D", color=INK, ms=4.2, mec="white", mew=0.4, clip_on=False, zorder=3); ax.plot(a, j, "o", color=ALARM, ms=4.8, mec="white", mew=0.4, clip_on=False, zorder=3)
finish(ax, range(5), [n for _, n in des], [0, 0.5, 1], (0, 1.0), 4.6)
for x, m, c, s in ((86, "o", ALARM, "all five rates"), (142, "D", INK, "average gap")): pg.plot(x, 147, m, color=c, ms=4.4); pg.text(x + 5, 147, s, color=c, va="center", fontsize=7.2)
pg.text(126, 229, "Coverage", ha="center", va="center")
head(pg, 199, 126, "d", "Letter case changes a rate (E36)", 189, VIO); card(bg, 199, 138, 189, 98)
ax = axes(fig, 284, 150, 74, 60); ys = [0, 1, 2.4]
for y, (s, x) in zip(ys, (("deepseek", "ignoring case"), ("deepseek", "exact case"), ("gpt", "ignoring case"))):
    r = get("E36", s, x); interval(ax, y, r, INK, "white" if x == "exact case" else None); ax.annotate(f"{round(100 * f(r['y']))}/100", (0.1, y), (5, 0), textcoords="offset points", va="center", fontsize=7.2, annotation_clip=False)
finish(ax, ys, ["ignoring case", "exact case", "ignoring case"], [0, 0.05, 0.1], (-0.002, 0.1), 3.0)
for y, s in ((0.5, "V4.1-\nFlash"), (2.4, "gpt-\n6.2-sol")): pg.text(205, 150 + 60 * (y + .6) / 3.6, s, fontweight="bold", va="center", fontsize=7.2, linespacing=1.1)
pg.text(321, 229, "Reviewed breach rate", ha="center", va="center")
save(fig, "figS3_assurance", "Review of the same 50 cases lowers false alarms from 5 to 0 of 25 and misses from 12 to 1 of 25. Coverage is 0.998 for the calibrated set, 0.948 with known error rates and 0.850 jointly. Joint coverage of five family rates falls far below 0.95 when templates differ. One model drops from 4 to 1 in 100 when exact case is required; the other has none.")
