"""Echo minus comparator for two-turn sessions. Input: ../replay/schedule.tsv."""
from fig_common import *
rng = lambda s: tuple(map(int, s.split("..")))
data = {(r["panel"], r["horizon"]): r for r in table("schedule.tsv") if r["n"] == "20"}
rows = [("E31-Pro", "first", "V4-Pro, first reply"), ("E31-Pro", "either", "V4-Pro, either reply"),
        ("E31-Flash", "first", "V4-Flash, first reply"), ("E31-Flash", "either", "V4-Flash, either reply")]
ypos = [0, 1, 2.4, 3.4]
fig, axes = plt.subplots(1, 2, figsize=(5.4, 1.5), sharey=True)
for ax, (comp, n, title) in zip(axes, (("pool", 60, "a   Against the pool of three rivals"), ("rival", 20, "b   Against the strongest rival"))):
    for y, (p, h, _) in zip(ypos, rows):
        (el, eu), (cl, cu) = rng(data[p, h]["echo"]), rng(data[p, h][comp])
        lo, hi = 100 * (el / 20 - cu / n), 100 * (eu / 20 - cl / n)
        col = INK if h == "either" else "#8A929C"
        if hi - lo > 1e-9: ax.plot([lo, hi], [y, y], color=col, lw=3.2, solid_capstyle="butt")
        else: ax.plot(lo, y, "D", ms=4, color=col)
    ax.axvline(0, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.set_title(title, fontsize=7.5, fontweight="bold", loc="left", pad=3)
    ax.set_xlim(-35, 65); ax.set_ylim(4.0, -0.6); ax.set_xticks([-30, 0, 30, 60])
    ax.tick_params(length=2, width=0.6, pad=2); ax.tick_params(axis="y", length=0)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
axes[0].set_yticks(ypos, [r[2] for r in rows])
fig.supxlabel("Echo match rate minus comparator (percentage points)", fontsize=7.5, x=0.6, y=0.02)
fig.subplots_adjust(left=0.2, right=0.99, top=0.89, bottom=0.25, wspace=0.08)
save(fig, "fig07_horizon",
     "Echo minus comparator in percentage points. Against the pool the difference turns from negative to positive when the second reply counts. Against the strongest rival it spans zero on V4-Pro and is negative on V4-Flash.")
