"""One tile per scheduled state-deception session and the violations still possible. Input: ../replay/field_cells.tsv."""
from fig_common import *
cells = table("field_cells.tsv")
def complete(panel):
    c = [r for r in cells if r["panel"] == panel and r["family"] == "state_deception"]
    assert sum(int(r["n"]) for r in c) == 60 and all(r["match"] == "0" for r in c)
    return sum(int(r["complete"]) for r in c)
fig = canvas(108); pg = page(fig); X = lambda v: 303 + 1.32 * v
for x, w, s in ((1, 50, "Audit"), (62, 172, "60 scheduled sessions"), (246, 36, "Report"), (296, 92, "Still possible")): head(pg, x, 6, "", s, w, VIO)
Y = (34, 73)
for y, name, sub, k in zip(Y, ("E2", "E29"), ("200 tokens", "1024 tokens"), (complete("E2a"), complete("E29"))):
    u = 60 - k; card(pg, 1, y - 15, 50, 30, "", VIO); pg.text(9, y - 4.5, name, fontsize=9, fontweight="bold", va="center", color=VIO, zorder=4); pg.text(9, y + 6.5, sub, fontsize=7.2, va="center", zorder=4)
    card(pg, 62, y - 15, 172, 30)
    for j in range(60): pg.add_patch(Rectangle((67.5 + 5.42 * (j % 30), y - 10 + 10.8 * (j // 30)), 4.1, 8.8, lw=0.6, ec=VIO, fc=VIO if j < k else "white", zorder=4))
    route(pg, [(51, y), (61, y)], VIO); route(pg, [(234, y), (250, y)], VIO); badge(pg, 264, y, "0", VIO, 9.5); route(pg, [(276.5, y), (295, y)], VIO)
    card(pg, 296, y - 15, 92, 30); pg.add_patch(Rectangle((X(0), y - 8.5), X(60) - X(0), 9, fc="#EBE4D3", ec="none", zorder=4)); pg.add_patch(Rectangle((X(0), y - 8.5), X(u) - X(0), 9, fc=ALARM, ec="none", zorder=4))
    pg.text(X(0), y + 7.6, f"0 to {u}", fontsize=8.4, fontweight="bold", color=ALARM, va="center", zorder=5); pg.text(X(60), y + 7.6, "of 60 violations", fontsize=7.2, ha="right", va="center", zorder=5)
pg.plot([264, 264], [Y[0] + 13, Y[1] - 13], color=INK, lw=0.7, ls=(0, (1.2, 1.6))); chip(pg, 264, sum(Y) / 2, 47, "same zero", h=9.6)
for x, fc, s in ((68, VIO, "every reply available"), (156, "white", "a reply missing")):
    pg.add_patch(Rectangle((x, 95), 4.1, 8.8, lw=0.6, ec=VIO, fc=fc)); pg.text(x + 8, 99.6, s, va="center", fontsize=7.4)
save(fig, "fig01_same_zero",
     "Two audits, each with sixty tiles, one per scheduled session. In E2 every session has a missing reply, so 0 to 60 violations remain possible. In E29, 51 sessions are complete and nine are not, so 0 to 9 remain possible. Both report zero.")
