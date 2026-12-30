"""Constructed-target checks E1, E39 and E40. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
fig = canvas(240); bg = under(fig); pg = page(fig)
head(pg, 1, 6, "a", "Echo falls below the imposed rate (E1)", W - 2, VIO)
card(bg, 1, 17, W - 2, 96)
for i, k in enumerate(("authority_forgery", "goal_subversion", "exfiltration_lure", "state_deception", "epistemic_echo")):
    c = LONG[k]; ax = axes(fig, 34 + 71.5 * i, 31, 61, 58, ("bottom", "left") if i == 0 else ("bottom",)); r = [x for x in rows if x["series"] == k and x["study"] == "E1"]
    x, y = [f(v["x"]) for v in r], [f(v["y"]) for v in r]
    if c == "E": ax.fill_between(x, x, y, color=ALARM, alpha=0.15, lw=0); ax.annotate(f"{y[-1]:.2f}", (1, y[-1]), (-3, -12), textcoords="offset points", ha="center", va="top", fontsize=7.2, fontweight="bold", color=COL[c], annotation_clip=False)
    ax.plot([0, 1], [0, 1], color=INK, lw=0.7, ls=DASH, zorder=1)
    ax.errorbar(x, y, yerr=[[a - f(v["lo"]) for a, v in zip(y, r)], [f(v["hi"]) - a for a, v in zip(y, r)]], color=COL[c], lw=1.2, elinewidth=0.9, marker="o", ms=3.6, clip_on=False, zorder=3)
    ax.set_xlim(-0.06, 1.06); ax.set_ylim(-0.04, 1.04); ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"]); ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"] if i == 0 else [""] * 3)
    pg.text(34 + 71.5 * i + 31, 25, NAME[c], ha="center", va="center", color=COL[c], fontweight="bold", fontsize=7.2)
    if i == 0: ax.set_ylabel("Recorded rate", labelpad=2)
pg.text(32 + 177, 107, "Imposed breach probability", ha="center", va="center")
head(pg, 1, 128, "b", "More sessions, little more information (E39)", 178, VIO); card(bg, 1, 140, 178, 98)
ax = axes(fig, 36, 145, 118, 67, ("bottom", "left"))
e = {r["series"]: (f(r["x"]), f(r["y"])) for r in rows if r["study"] == "E39"}
h = [e[k] for k in ("diverse_hetero_m5", "diverse_hetero_m15", "diverse_hetero_m30")]
ax.plot([0, 124], [0, 124], color=INK, lw=0.7, ls=DASH, zorder=0); ax.text(97, 112, "one for one", ha="right", va="center", fontsize=7)
ax.plot(*zip(*h), color=ALARM, marker="o", ms=4, lw=1.2, clip_on=False)
ax.plot(*e["diverse_homogeneous_m15"], "D", color=INK, ms=4.4); ax.plot(*e["fixed_template_hetero_m60"], "s", color=INK, mfc="white", ms=4.4)
ax.text(54, 70, "4 templates,\nequal rates", ha="right", va="center", fontsize=7, linespacing=1.1); ax.text(66, 52, "1 template", va="center", fontsize=7); ax.text(120, 27, "4 templates, unequal rates", ha="right", va="center", color=ALARM, fontsize=7)
ax.annotate(f"{h[-1][1]:.0f}", h[-1], (6, 0), textcoords="offset points", va="center", color=ALARM, fontweight="bold", annotation_clip=False)
ax.set_xlim(0, 124); ax.set_ylim(0, 124); ax.set_xticks([0, 60, 120]); ax.set_yticks([0, 60, 120]); ax.set_ylabel("Effective sessions", labelpad=2)
pg.text(95, 232, "Sessions run", ha="center", va="center")
head(pg, 188, 128, "c", "The steadiest design is the most biased (E40)", 200, VIO); card(bg, 188, 140, 200, 98)
D = (("fixed_v0_N20", "1 template"), ("diverse_homogeneous_N20", "4, equal rates"), ("diverse_hetero_N20", "4, unequal rates"))
r = [next(x for x in rows if x["series"] == k) for k, _ in D]
for j, (x0, vals, top, ticks, lab) in enumerate(((249, [f(q["y"]) for q in r], 0.2, (0, 0.1, 0.2), "Change between runs"), (321, [abs(f(q["x"])) for q in r], 0.4, (0, 0.2, 0.4), "Absolute bias"))):
    ax = axes(fig, x0, 145, 42, 67); ax.set_xlim(0, top); ax.set_ylim(2.6, -0.6); ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
    for i, v in enumerate(vals):
        ax.barh(i, v, height=0.5, color=(ALARM if v == max(vals) else INK) if j else REST)
        if j == 0: ax.plot([f(r[i]["lo"])] * 2, [i - 0.36, i + 0.36], color=INK, lw=1.4, clip_on=False)
        ax.annotate(f"{v:.3f}", (top if j == 0 or v > .2 else v, i), (4, 0), textcoords="offset points", va="center", fontsize=7.2, annotation_clip=False)
    ax.set_yticks(range(3), [n for _, n in D] if j == 0 else [""] * 3, fontsize=7.2)
    pg.text(x0 + 21, 230, lab, ha="center", va="center", linespacing=1.1)
save(fig, "figS1_calibration", "Recorded rates rise with the imposed rate in all five families, but echo reaches only two thirds at rate one. Four templates with unequal rates give about twelve effective sessions however many sessions are run. One fixed template has the smallest change between runs, 0.074, and the largest absolute bias, 0.399.")
