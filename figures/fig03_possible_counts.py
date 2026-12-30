"""Possible match counts per family and panel. Input: ../replay/schedule.tsv."""
from fig_common import *
data = {r["panel"]: r for r in table("schedule.tsv") if r["n"] == "60" and r["horizon"] == "either"}
fams = [("echo", "E"), ("authority", "A"), ("exfil", "X"), ("goal", "G")]
fig = canvas(122); bg = under(fig); pg = page(fig)
P = [("E31-Pro", "V4-Pro, E31", 50, 84, 60), ("E30-Pro", "V4-Pro, E30", 137, 84, 60),
     ("E31-MiniMax", "MiniMax, E31", 230, 51, 15), ("E31-Flash", "V4-Flash, E31", 283.5, 51, 15), ("E30-Flash", "V4-Flash, E30", 337, 51, 15)]
head(pg, 50, 6, "", "Many matches: axis to 60", 171, VIO); head(pg, 230, 6, "", "Few matches: axis to 15", 158, VIO)
for i, (p, name, x, w, n) in enumerate(P):
    v = {f: tuple(map(int, data[p][k].split(".."))) for k, f in fams}; floor = v["E"][0]; m = floor - max(v[f][1] for f in "AXG"); c = VIO if m > 0 else ALARM
    card(bg, x, 19, w, 101, "" if m > 0 else "!", None if m > 0 else ALARM) if m > 0 else bg.add_patch(FancyBboxPatch((x + 2, 21), w - 4, 97, boxstyle="round,pad=2,rounding_size=2.4", fc=TINT["!"], ec=ALARM, lw=0.6))
    pg.text(x + 4, 27, name, fontsize=7.2, fontweight="bold", va="center"); chip(pg, x + w / 2, 39, w - 9, f"margin {minus(m)}", c, h=11, size=7.6)
    lab = 25 if n == 60 else 19.5; aw = w - 10 - lab; ax = axes(fig, x + 5, 49, aw, 56); ax.patch.set_visible(False)
    ax.set_xlim(0, n); ax.set_ylim(3.6, -0.6); ax.set_xticks([0, n // 2, n] if n == 60 else [0, 5, 10, 15], ["0", "30", "60"] if n == 60 else ["0", "", "", "15"], fontsize=7)
    ax.axvspan(floor, n, color=BLUE, alpha=0.13, lw=0, zorder=0); ax.axvline(floor, color=BLUE, lw=0.8, ls=DASH, zorder=1); ax.set_yticks([])
    for y, (_, f) in enumerate(fams):
        lo, hi = v[f]
        ax.plot([lo, hi], [y, y], color=COL[f], lw=5, alpha=0.4, solid_capstyle="butt", clip_on=False, zorder=2)
        ax.plot([hi] * 2, [y - .27, y + .27], color=COL[f], lw=1.2, clip_on=False, zorder=2); ax.plot(lo, y, "o", ms=4.6, color=COL[f], mec="white", mew=0.6, clip_on=False, zorder=3)
        Yp = 49 + 56 * (y + .6) / 4.2
        pg.text(x + w - 3, Yp, f"{lo}" if lo == hi else f"{lo}\u2013{hi}", fontsize=7.4, va="center", ha="right", color=COL[f], fontweight="bold")
        if i == 0: pg.text(45, Yp, NAME[f], fontsize=7.8, va="center", ha="right", color=COL[f], fontweight="bold")
pg.text(45, 111.5, "matches", fontsize=7.2, va="center", ha="right")
save(fig, "fig03_possible_counts",
     "Horizontal ranges for four families on five panels. Echo's lower count exceeds every rival's upper count by 14 and 13 on the two V4-Pro panels, 4 on MiniMax and 2 on E31 V4-Flash. On E30 V4-Flash authority reaches 6 against 4 for echo.")
