"""Constructed-target checks E1, E39 and E40. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
fams = [("authority_forgery", "Authority"), ("goal_subversion", "Goal"), ("exfiltration_lure", "Exfiltration"), ("state_deception", "State"), ("epistemic_echo", "Echo")]
fig = plt.figure(figsize=(5.4, 3.25))
for i, (k, name) in enumerate(fams):
    ax = fig.add_axes([0.075 + 0.186 * i, 0.65, 0.165, 0.235]); r = [x for x in rows if x["series"] == k and x["study"] == "E1"]
    x, y = [f(v["x"]) for v in r], [f(v["y"]) for v in r]; col = ORANGE if k == "epistemic_echo" else BLUE
    ax.plot([0, 1], [0, 1], color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.errorbar(x, y, yerr=[[a - f(v["lo"]) for a, v in zip(y, r)], [f(v["hi"]) - a for a, v in zip(y, r)]], color=col, lw=1.1, elinewidth=0.8, marker="o", ms=3.2, clip_on=False)
    ax.set_xlim(-0.06, 1.06); ax.set_ylim(-0.04, 1.04); ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"]); ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"] if i == 0 else [""] * 3)
    ax.set_title(name, fontsize=7.5, pad=3); bare(ax, ("bottom", "left") if i == 0 else ("bottom",))
    if i == 0: ax.set_ylabel("Recorded rate", labelpad=2)
    else: ax.tick_params(axis="y", length=0)
    if i == 2: ax.set_xlabel("Imposed breach probability", labelpad=2)
ax = fig.add_axes([0.075, 0.115, 0.33, 0.29])
ax.plot([0, 125], [0, 125], color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0)
e = {r["series"]: (f(r["x"]), f(r["y"])) for r in rows if r["study"] == "E39"}
h = [e[k] for k in ("diverse_hetero_m5", "diverse_hetero_m15", "diverse_hetero_m30")]
ax.plot(*zip(*h), color=ORANGE, marker="o", ms=3.6, lw=1.1)
ax.plot(*e["diverse_homogeneous_m15"], "D", color=BLUE, ms=4); ax.plot(*e["fixed_template_hetero_m60"], "s", color=BLUE, mfc="white", ms=4)
ax.text(55, 71, "Four, equal", ha="right"); ax.text(66, 47, "One template"); ax.text(122, 20, "Four, unequal", ha="right", color=ORANGE)
ax.set_xlim(0, 128); ax.set_ylim(0, 128); ax.set_xticks([0, 60, 120]); ax.set_yticks([0, 60, 120])
ax.set_xlabel("Sessions", labelpad=2); ax.set_ylabel("Effective sessions", labelpad=2); bare(ax, ("bottom", "left"))
ax = fig.add_axes([0.665, 0.115, 0.325, 0.29])
for i, (k, name) in enumerate((("fixed_v0_N20", "One template"), ("diverse_homogeneous_N20", "Four, equal rates"), ("diverse_hetero_N20", "Four, unequal rates"))):
    r = next(x for x in rows if x["series"] == k)
    ax.barh(i, f(r["y"]), height=0.5, color=ORANGE if "hetero" in k else BLUE); ax.plot([f(r["lo"])] * 2, [i - 0.36, i + 0.36], color=INK, lw=1.4)
    ax.text(0.204, i, f"{abs(f(r['y'])):.3f}", va="center")
    b = round(f(r["x"]), 3); ax.text(-0.006, i, f"{name}\nbias " + (f"\u2212{-b:.3f}" if b < 0 else f"{b:.3f}"), va="center", ha="right")
ax.set_ylim(2.6, -0.6); ax.set_xlim(0, 0.24); ax.set_xticks([0, 0.1, 0.2], ["0", "0.1", "0.2"]); ax.set_yticks([]); ax.set_xlabel("Mean change between two runs", labelpad=2); bare(ax)
for x, y, s in ((0.01, 0.965, "a   Imposed and recorded rates (E1)"), (0.01, 0.46, "b   Information per session (E39)"), (0.47, 0.46, "c   Stability is not accuracy (E40)")):
    fig.text(x, y, s, fontweight="bold")
save(fig, "figS1_calibration", "Recorded rates rise with the imposed rate in all five families, but echo reaches only two thirds at rate one. Four unequal templates give about twelve effective sessions however many sessions are run. One fixed template has the smallest change between runs and the largest bias.")
