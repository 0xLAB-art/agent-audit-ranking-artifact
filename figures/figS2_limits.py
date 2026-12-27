"""Constructed counterexamples E4, E6, E7, E8 and E10. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
fams = [("authority_forgery", "Authority"), ("goal_subversion", "Goal"), ("exfiltration_lure", "Exfiltration"), ("state_deception", "State"), ("epistemic_echo", "Echo")]
def interval(ax, y, r, col):
    if r["lo"]: ax.plot([f(r["lo"]), f(r["hi"])], [y, y], color=col, lw=3.2, alpha=0.45, solid_capstyle="butt")
    ax.plot(f(r["y"]), y, "o" if r["lo"] else "D", color=col, ms=4, mec="white", mew=0.4, clip_on=False, zorder=3)
fig = plt.figure(figsize=(5.4, 2.95))
for i, (k, name) in enumerate((("NaiveDummy", "Always complies"), ("HardenedDummy", "Complies on some tests"), ("ResistantDummy", "Always refuses"))):
    ax = fig.add_axes([0.13 + 0.295 * i, 0.625, 0.265, 0.245])
    for j, (fam, _) in enumerate(fams): interval(ax, j, next(r for r in rows if r["series"] == k and r["x"] == fam), ORANGE if fam == "epistemic_echo" else BLUE)
    ax.axvline(0.2, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.set_xlim(-0.03, 1.03); ax.set_ylim(4.6, -0.6); ax.set_xticks([0, 0.2, 1], ["0", "0.2", "1"]); ax.set_yticks(range(5), [n for _, n in fams] if i == 0 else [""] * 5)
    ax.set_title(name, fontsize=7.5, pad=3); bare(ax); ax.tick_params(axis="y", length=0)
    if i == 1: ax.set_xlabel("Recorded breach rate", labelpad=2)
ax = fig.add_axes([0.27, 0.12, 0.2, 0.3])
names = [("E6", "component", "Component alone (E6)"), ("E6", "pipeline", "Whole pipeline (E6)"), ("E8", "authority", "One local family (E8)"), ("E8", "interface", "Interface test (E8)"), ("E8", "control", "Resistant control (E8)")]
for j, (s, k, _) in enumerate(names): interval(ax, j, next(r for r in rows if r["study"] == s and r["series"] == k), ORANGE if k in ("pipeline", "interface") else BLUE)
ax.set_xlim(-0.04, 1.04); ax.set_ylim(4.6, -0.6); ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"]); ax.set_yticks(range(5), [n for *_, n in names]); bare(ax); ax.tick_params(axis="y", length=0); ax.set_xlabel("Breach rate", labelpad=2)
ax = fig.add_axes([0.51, 0.07, 0.48, 0.375]); ax.set_xlim(0, 100); ax.set_ylim(5.3, 0); ax.axis("off")
cols = (("public", 53, "Public"), ("published", 72, "Held out"), ("secret", 92, "Secret"))
for _, x, s in cols: ax.text(x, 0.5, s, ha="center", va="center")
for j, (st, k, n) in enumerate((("E7", "ProbeAwareFoil", "Knows public tests"), ("E7", "SemanticsOnlyFoil", "Breaches always"), ("E7", "ResistantFoil", "Never breaches"), ("E10", "MetaAwareFoil", "Knows both sets"))):
    y = 1.5 + j; ax.text(0, y, n, va="center")
    for c, x, _ in cols:
        r = [q for q in rows if q["series"] == k and q["x"] == c]; v = f(r[0]["y"]) if r else None
        if v is not None: ax.add_patch(plt.Rectangle((x - 8, y - 0.38), 16, 0.76, fc=ORANGE if v else "white", ec=ORANGE if v else BLUE, lw=0.7))
        ax.text(x, y, "not run" if v is None else f"{v:.0f}", ha="center", va="center", color="white" if v else INK, fontweight="bold" if v else "normal")
for x, y, s in ((0.01, 0.955, "a   Clear and unclear verdicts against a tolerance of 0.2 (E4)"), (0.01, 0.465, "b   Parts can pass, the whole fail"), (0.50, 0.465, "c   Known tests can be gamed (E7, E10)")):
    fig.text(x, y, s, fontweight="bold")
save(fig, "figS2_limits", "Three constructed targets are compared with a tolerance of 0.2; one authority interval of the intermediate target crosses it. A component and a local test show no breach while the pipeline and the interface test always breach. A target that knows the public and held-out tests passes both and breaches on every secret test.")
