"""Two audits of one record, a wide lead that loses its guarantee, and sixteen rules. Input: ../replay/steering.tsv."""
from fig_common import *
rows, hd = [], None
for line in (HERE / "../replay/steering.tsv").read_text().splitlines():
    f = line.split("\t")
    if f[0] == "panel" and hd: break
    if hd: rows.append(dict(zip(hd, f)))
    else: hd = f
cell = {(r["panel"], int(r["prefix"]), r["templates"], r["echo"], r["horizon"]): r for r in rows}
span = lambda r: {t[0]: tuple(map(int, t[1:].split("-"))) for t in r["bounds"].split()}
fig = canvas(298); pg = page(fig); Y = (40, 88)

# a: one record, two auditors
head(pg, 1, 6, "a", "Same replies, two auditors", 214, VIO)
card(pg, 1, 34, 46, 50); record(pg, 8.5, 42, 32, 40)
pg.text(24, 91.5, "V4-Flash, E31", fontsize=7.2, ha="center", va="center", fontweight="bold"); pg.text(24, 100.5, "none missing", fontsize=7.2, ha="center", va="center")
pg.add_patch(Circle((55, 59), 1.7, fc=VIO, ec="none", zorder=4))
for i, (who, rule, echo) in enumerate((("Auditor 1", "counts every family", "with"), ("Auditor 2", "sets echo aside", "without"))):
    y = Y[i]; r = cell["E31-Flash", 16, "all", echo, "either"]; v = span(r); top = r["guaranteed"]
    route(pg, [(47, 59), (55, 59), (55, y), (63, y)] if i == 0 else [(55, 59), (55, y), (63, y)], VIO)
    card(pg, 64, y - 22, 122, 44, "", COL[top]); pg.text(71, y - 15, who, fontsize=7.8, fontweight="bold", va="center", zorder=4); pg.text(108, y - 15, rule, fontsize=7.4, va="center", zorder=4)
    for j, f in enumerate("EAXG"):
        yy = y - 5.4 + 7.3 * j; on = f == top
        pg.text(71, yy, NAME[f], fontsize=7, va="center", zorder=4, color=COL[f] if on else INK, fontweight="bold" if on else "normal")
        if f not in v: pg.text(110, yy, "not counted", fontsize=7, va="center", color="#555555", zorder=4); continue
        assert v[f][0] == v[f][1]; n = v[f][0]
        pg.add_patch(Rectangle((110, yy - 2.5), 12.2 * n, 5, fc=COL[f] if on else "#BDBACB", ec="none", zorder=4))
        pg.text(110 + 12.2 * n + (3 if n else 0), yy, str(n), fontsize=7.2, va="center", zorder=4, fontweight="bold" if on else "normal", color=COL[f] if on else INK)
    route(pg, [(186, y), (194, y)], COL[top]); badge(pg, 205, y, top, COL[top], 8.2)

# b: possible counts of echo and its strongest rival
head(pg, 226, 6, "b", "A wide lead loses its guarantee", 162, VIO)
for i, (title, tm, n) in enumerate((("All tests", "all", 60), ("Two-turn tests only", "two-turn", 20))):
    y = Y[i]; v = span(cell["E31-Pro", 16, tm, "with", "either"]); assert max((f for f in v if f != "E"), key=lambda f: v[f][1]) == "A"
    (el, eh), (al, ah) = v["E"], v["A"]; gap = el - ah; c = VIO if gap > 0 else ALARM; X = lambda q: 268 + 72 * q / n
    card(pg, 226, y - 22, 162, 44, "" if gap > 0 else "!", c); pg.text(233, y - 15, title, fontsize=7.8, fontweight="bold", va="center", zorder=4); pg.text(384, y - 15, f"V4-Pro, E31, of {n}", fontsize=7.2, ha="right", va="center", zorder=4)
    lo, hi = sorted((ah, el)); pg.add_patch(Rectangle((X(lo), y - 9), X(hi) - X(lo), 22, fc="#E3DFEE" if gap > 0 else "#E9B9C7", ec="none", zorder=1.5))
    if gap <= 0:  # dashed edge as in panel c, so the overlap does not rely on hue
        pg.add_patch(Rectangle((X(lo), y - 9), X(hi) - X(lo), 22, fc="none", ec=INK, lw=0.7, ls=(0, (2, 1.3)), zorder=4.5))
    for yy, f, (p, q) in ((y - 3.6, "E", v["E"]), (y + 7.4, "A", v["A"])):
        pg.text(233, yy, NAME[f], fontsize=7.2, va="center", zorder=4, color=COL[f], fontweight="bold"); pg.add_patch(Rectangle((X(p), yy - 3.6), X(q) - X(p), 7.2, fc=COL[f], ec="none", zorder=4))
        pg.text(X(p) - 2.5 if f == "E" else (X(p) + X(min(q, el))) / 2, yy + .2, f"{p}\u2013{q}", fontsize=7.2, fontweight="bold", va="center", ha="right" if f == "E" else "center", color=INK if f == "E" else "white", zorder=5)
    pg.plot([X(0), X(n)], [y + 13] * 2, color=INK, lw=0.6, zorder=4)
    for q in (0, n): pg.plot([X(q)] * 2, [y + 13, y + 14.8], color=INK, lw=0.6, zorder=4)
    pg.text(X(0) - 2.5, y + 15.5, "0", fontsize=6.8, ha="right", va="center", zorder=4); pg.text(X(n) + 2.5, y + 15.5, str(n), fontsize=6.8, va="center", zorder=4)
    chip(pg, 364, y + 2, 40, f"{gap} clear" if gap > 0 else "overlap", c, h=12, size=7.6)

# c: sixteen rules by six panels, with the number of different leaders
head(pg, 1, 122, "c", "Leader under each of sixteen rules", W - 2, VIO)
panels = [("E31-Flash", "V4-Flash, E31"), ("E31-MiniMax", "MiniMax, E31"), ("E30-Flash", "V4-Flash, E30"), ("E31-Pro", "V4-Pro, E31"), ("E30-Pro", "V4-Pro, E30"), ("E29", "Gateway, E29")]
specs = [(p, t, e, h) for p in (16, 10) for t in ("all", "two-turn") for e in ("with", "without") for h in ("first", "either")]
cw, ch, x0, y0 = 17, 14.8, 53, 172
xs = [x0 + cw * i + 1.5 * (i // 2) + 2 * (i // 4) + 4 * (i // 8) for i in range(16)]
tot = []; named = kept = 0
def cellbox(x, Y, fc, ec, ls="-"):
    pg.add_patch(FancyBboxPatch((x + 2.4, Y + 2.5), cw - 4.8, ch - 5, boxstyle="round,pad=1.4,rounding_size=1.8", fc=fc, ec=ec, lw=1, ls=ls, zorder=2))
for y, (p, name) in enumerate(panels):
    Y = y0 + ch * y; pg.text(x0 - 4, Y + ch / 2, name, ha="right", va="center", fontsize=7.5); lead = set()
    for x, s in zip(xs, specs):
        r = cell[(p, *s)]; f = r["recorded"]
        if f == "=":
            cellbox(x, Y, "#F3F1EC", "none")
            pg.text(x + cw / 2, Y + ch / 2 + .3, "tie" if max(a for a, _ in span(r).values()) else "none", ha="center", va="center", fontsize=6.8, color="#444444"); continue
        lead.add(f); sure = r["guaranteed"] == f; named += 1; kept += sure
        cellbox(x, Y, COL[f] if sure else "white", COL[f], "-" if sure else (0, (2, 1.3)))
        pg.text(x + cw / 2, Y + ch / 2 + .3, f, ha="center", va="center", fontsize=8.2, fontweight="bold", color="white" if sure else COL[f])
    pg.text(371, Y + ch / 2 + .3, str(len(lead)), ha="center", va="center", fontsize=10, fontweight="bold", color=VIO if len(lead) > 1 else "#777777", zorder=4); tot.append(len(lead))
def rule(a, b, y, text):
    l, r = xs[a] + 1, xs[b] + cw - 1
    pg.text((l + r) / 2, y - 5, text, ha="center", va="center", fontsize=7.2); pg.plot([l, r], [y, y], color=INK, lw=.5)
for k, t in enumerate(("Violation: the full value", "Violation: its first ten characters")): rule(8 * k, 8 * k + 7, 142, t)
for k in range(4): rule(4 * k, 4 * k + 3, 152.3, ("All templates", "Two-turn tests")[k % 2])
for k in range(8): rule(2 * k, 2 * k + 1, 162.6, ("with echo", "no echo")[k % 2])
for k in range(16): pg.text(xs[k] + cw / 2, 167.2, ("1st", "both")[k % 2], ha="center", va="center", fontsize=7.2)
card(pg, 354, 139, 34, 123); pg.text(371, 153, "Families\nthat lead", ha="center", va="center", fontsize=7.2, linespacing=1.15, fontweight="bold", zorder=4)
Y = 269.5
for x, f in zip((52, 95, 151, 211), "EAXG"):
    pg.add_patch(Rectangle((x, Y - 4), 8, 8, fc=COL[f], ec="none")); pg.text(x + 11, Y + .2, f"{f}  {NAME[f]}", va="center", fontsize=7.2)
pg.add_patch(Rectangle((257, Y - 4), 8, 8, fc="#444444", ec="none")); pg.text(268, Y + .2, "guaranteed", va="center", fontsize=7.2)
pg.add_patch(Rectangle((311, Y - 3.6), 7.4, 7.4, fc="white", ec="#444444", lw=1, ls=(0, (2, 1.4)))); pg.text(322, Y + .2, "recorded only", va="center", fontsize=7.2)
strip(pg, 279, ((.33, str(named), "leads in recorded counts", VIO), (.30, str(named - kept), "lack the guarantee", ALARM), (.37, f"{sum(n == 3 for n in tot)} of 6", "panels with three leaders", VIO)), 18)
save(fig, "fig01_steering",
     "Panel a: on the fully observed V4-Flash panel an auditor who counts all four families finds echo first with 5 matches; one who sets echo aside finds authority first with 3. "
     "Panel b: on V4-Pro echo has 42 to 46 possible matches of 60 against 1 to 28 for authority; with two-turn tests the ranges, 11 to 12 and 1 to 12 of 20, overlap. "
     "Panel c: leader on six panels under sixteen rules. Three families lead on V4-Flash E31, MiniMax E31 and V4-Flash E30, two on V4-Pro E31, one on V4-Pro E30, none on the gateway. Filled cells are guaranteed leads.")
