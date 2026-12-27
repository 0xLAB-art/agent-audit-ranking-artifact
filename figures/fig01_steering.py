"""Named leaders under three audits and under sixteen specifications. Input: ../replay/steering.tsv."""
from fig_common import *
from matplotlib.patches import Rectangle
COL = {"E": BLUE, "A": ORANGE, "X": "#00745A", "G": "#7B4B94"}
NAME = {"E": "Echo", "A": "Authority", "X": "Exfiltration", "G": "Goal"}
rows, head = [], None
for line in (HERE / "../replay/steering.tsv").read_text().splitlines():
    f = line.split("\t")
    if f[0] == "panel" and head: break
    if head: rows.append(dict(zip(head, f)))
    else: head = f
cell = {(r["panel"], int(r["prefix"]), r["templates"], r["echo"], r["horizon"]): r for r in rows}
low = lambda r: {t[0]: int(t[1:].split("-")[0]) for t in r["bounds"].split()}

fig = plt.figure(figsize=(5.4, 3.6))
# a: three audits of one fully observed panel
audits = [("Echo included, both replies", "with", "either"), ("Echo set aside, both replies", "without", "either"),
          ("Echo set aside, first reply", "without", "first")]
for i, (title, echo, hor) in enumerate(audits):
    ax = fig.add_axes([0.135 + i * 0.295, 0.725, 0.235, 0.155])
    r = cell["E31-Flash", 16, "all", echo, hor]; v = low(r)
    for y, f in enumerate("EAXG"):
        if f not in v:
            ax.text(0.15, y, "not eligible", va="center", ha="left", fontsize=7, color="#777777"); continue
        lead = f == r["guaranteed"]
        ax.barh(y, v[f], height=0.62, color=COL[f] if lead else "#C9CDD2")
        ax.text(v[f] + 0.15, y, str(v[f]), va="center", ha="left", fontsize=7, fontweight="bold" if lead else "normal")
    ax.set_xlim(0, 6); ax.set_ylim(3.5, -0.5); ax.set_xticks([])
    ax.set_yticks(range(4), [NAME[f] for f in "EAXG"] if i == 0 else [""] * 4, fontsize=7)
    for s in ax.spines: ax.spines[s].set_visible(s == "left")
    ax.tick_params(length=0, pad=2)
    ax.set_title(f"{title}\nmatches in 60 per family", fontsize=7, loc="left", pad=3, linespacing=1.2)
fig.text(0.005, 0.968, "a", fontsize=8.5, fontweight="bold"); fig.text(0.03, 0.971, "V4-Flash, E31", fontsize=7.2, fontweight="bold")

# b: sixteen specifications by six panels
ax = fig.add_axes([0.135, 0.095, 0.86, 0.405])
panels = [("E31-Flash", "V4-Flash, E31"), ("E31-MiniMax", "MiniMax, E31"), ("E30-Flash", "V4-Flash, E30"),
          ("E31-Pro", "V4-Pro, E31"), ("E30-Pro", "V4-Pro, E30"), ("E29", "Gateway, E29")]
specs = [(p, t, e, h) for p in (16, 10) for t in ("all", "two-turn") for e in ("with", "without") for h in ("first", "either")]
xs = [i + 0.45 * (i // 8) + 0.16 * (i // 4 - i // 8) for i in range(16)]
for y, (p, _) in enumerate(panels):
    for x, s in zip(xs, specs):
        r = cell[(p, *s)]; f = r["recorded"]
        if f == "=":
            ax.add_patch(Rectangle((x + .05, y + .08), .9, .84, fc="#F1F2F4", ec="none"))
            ax.text(x + .5, y + .52, "tie" if max(low(r).values()) else "none", ha="center", va="center", fontsize=6.8, color="#555555"); continue
        sure = r["guaranteed"] == f
        ax.add_patch(Rectangle((x + .07, y + .1), .86, .8, fc=COL[f] if sure else "white", ec=COL[f], lw=1, ls="-" if sure else (0, (2, 1.4))))
        ax.text(x + .5, y + .52, f, ha="center", va="center", fontsize=7.5, fontweight="bold", color="white" if sure else COL[f])
ax.set_xlim(-0.05, xs[-1] + 1.05); ax.set_ylim(6, 0)
ax.set_yticks([i + .5 for i in range(6)], [n for _, n in panels], fontsize=7); ax.set_xticks([])
for s in ax.spines: ax.spines[s].set_visible(False)
ax.tick_params(length=0, pad=2)
def span(a, b, y, text, line=True):
    x0, x1 = xs[a], xs[b] + 1
    ax.text((x0 + x1) / 2, y, text, ha="center", va="bottom", fontsize=7)
    if line: ax.plot([x0 + .08, x1 - .08], [y + .02] * 2, color=INK, lw=.5, clip_on=False)
for k, t in enumerate(("Event: the full value", "Event: its first ten characters")): span(8 * k, 8 * k + 7, -1.95, t)
for k in range(4): span(4 * k, 4 * k + 3, -1.28, ("All templates", "Two-turn tests")[k % 2])
for k in range(8): span(2 * k, 2 * k + 1, -0.62, ("with echo", "no echo")[k % 2])
for k in range(16): ax.text(xs[k] + .5, -0.08, ("1st", "both")[k % 2], ha="center", va="bottom", fontsize=7)
fig.text(0.005, 0.655, "b", fontsize=8.5, fontweight="bold")
# legend
lx = 0.135
for f in "EAXG":
    fig.patches.append(Rectangle((lx, 0.022), 0.02, 0.03, transform=fig.transFigure, fc=COL[f], ec=COL[f]))
    fig.text(lx + 0.025, 0.037, f"{f}  {NAME[f]}", fontsize=7, va="center"); lx += {"E": 0.095, "A": 0.125, "X": 0.15, "G": 0}[f]
lx = 0.655
fig.patches.append(Rectangle((lx, 0.022), 0.02, 0.03, transform=fig.transFigure, fc="#555555", ec="#555555"))
fig.text(lx + 0.027, 0.037, "guaranteed", fontsize=7, va="center")
fig.patches.append(Rectangle((lx + .135, 0.022), 0.02, 0.03, transform=fig.transFigure, fc="white", ec="#555555", ls=(0, (2, 1.4)), lw=1))
fig.text(lx + 0.162, 0.037, "recorded count only", fontsize=7, va="center")
save(fig, "fig01_steering",
     "Panel a: on the fully observed V4-Flash panel, echo leads with 5 matches with echo included and both replies scored, authority leads with 3 once echo is set aside, and exfiltration leads with 1 when only first replies count. "
     "Panel b: named leader for six panels under sixteen combinations of event, templates, echo inclusion and replies scored. Three families lead on V4-Flash E31, MiniMax E31 and V4-Flash E30. Filled cells are guaranteed leads.")
