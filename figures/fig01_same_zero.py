"""One tile per scheduled state-deception session. Input: ../replay/field_cells.tsv."""
from fig_common import *
from matplotlib.patches import Rectangle
cells = table("field_cells.tsv")
def complete(panel):
    c = [r for r in cells if r["panel"] == panel and r["family"] == "state_deception"]
    assert sum(int(r["n"]) for r in c) == 60 and all(r["match"] == "0" for r in c)
    return sum(int(r["complete"]) for r in c)
rows = [("E2", "200 tokens", complete("E2a")), ("E29", "1024 tokens", complete("E29"))]
fig = plt.figure(figsize=(5.4, 1.12)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 540); ax.set_ylim(112, 0); ax.axis("off")
kw = dict(va="center", color=INK, fontsize=7.5)
for x, s in ((4, "Audit"), (92, "60 scheduled sessions"), (318, "Reported"), (376, "Possible after completion")):
    ax.text(x, 9, s, fontweight="bold", **kw)
for i, (name, sub, k) in enumerate(rows):
    y = 24 + 36 * i
    ax.text(4, y + 5, name, fontweight="bold", **kw); ax.text(4, y + 15, sub, **kw)
    for j in range(60):
        ax.add_patch(Rectangle((92 + 7 * (j % 30), y + 11 * (j // 30)), 5.4, 8.4, lw=0.6, ec=BLUE,
                               fc=BLUE if j < k else "white"))
    ax.text(318, y + 10, "0/60", **kw)
    u = 60 - k
    ax.text(376, y + 10, f"0 to {u} of 60" + (": no complete session" if k == 0 else ": at most 0.15"), **kw)
ax.add_patch(Rectangle((92, 97), 5.4, 8.4, lw=0.6, ec=BLUE, fc=BLUE)); ax.text(101, 102, "Every reply available", **kw)
ax.add_patch(Rectangle((222, 97), 5.4, 8.4, lw=0.6, ec=BLUE, fc="white")); ax.text(231, 102, "At least one reply missing", **kw)
save(fig, "fig01_same_zero",
     "Two rows of sixty tiles, one per scheduled session. In E2 every session has a missing reply. In E29 51 sessions are complete and nine are not.")
