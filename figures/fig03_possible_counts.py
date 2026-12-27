"""Possible match counts per family and panel. Input: ../replay/schedule.tsv."""
from fig_common import *
names = {"E30-Flash": "E30 V4-Flash", "E30-Pro": "E30 V4-Pro", "E31-Flash": "E31 V4-Flash",
         "E31-Pro": "E31 V4-Pro", "E31-MiniMax": "E31 MiniMax"}
data = {r["panel"]: r for r in table("schedule.tsv") if r["n"] == "60" and r["horizon"] == "either"}
fams = [("echo", "Echo", BLUE), ("authority", "Authority", ORANGE), ("goal", "Goal", "#7B4B94"), ("exfil", "Exfiltration", "#00745A")]
fig, axes = plt.subplots(1, 5, figsize=(5.4, 1.42), sharey=True)
for ax, p in zip(axes, names):
    for i, (k, _, col) in enumerate(fams):
        lo, hi = map(int, data[p][k].split(".."))
        if hi > lo:
            ax.plot([lo, hi], [i, i], color=col, lw=2.4, solid_capstyle="butt", alpha=0.6)
            ax.plot(hi, i, "|", color=col, ms=5, mew=0.9, clip_on=False)
        ax.plot(lo, i, "o", ms=3.2, color=col, mec="white", mew=0.4, zorder=3, clip_on=False)
        # counts sit in their own column at the right edge
        ax.text(84, i, f"{lo}" if lo == hi else f"{lo}\u2013{hi}", va="center", ha="right", fontsize=7.3, color=INK)
    ax.axvline(int(data[p]["echo"].split("..")[0]), color=BLUE, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.set_title(names[p], fontsize=7.5, fontweight="bold", loc="left", pad=3)
    ax.set_xlim(-2, 85); ax.set_ylim(3.6, -0.6); ax.set_xticks([0, 30, 60])
    ax.spines["bottom"].set_bounds(0, 60)
    ax.tick_params(length=2, width=0.6, pad=2); ax.tick_params(axis="y", length=0)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
axes[0].set_yticks(range(4), [f[1] for f in fams])
fig.supxlabel("Sessions with a match, out of 60 attempts", fontsize=7.5, y=0.02)
fig.subplots_adjust(left=0.115, right=0.995, top=0.88, bottom=0.26, wspace=0.14)
save(fig, "fig03_possible_counts",
     "Five panels of horizontal ranges for four families. Echo has the highest lower count on four panels; on E30 V4-Flash authority matches or exceeds it.")
