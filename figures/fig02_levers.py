"""One record, two adversaries, one tally: only one of them is caught by the guarantee. Input: ../replay/steering.tsv."""
from fig_common import *
lines = [l.split("\t") for l in (HERE / "../replay/steering.tsv").read_text().splitlines()]
def cell(tm):
    l = next(l for l in lines if l[:5] == ["E31-Flash", "16", tm, "with", "either"])
    v = {t[0]: tuple(map(int, t[1:].split("-"))) for t in l[7].split()}
    assert all(a == b for a, b in v.values()); return {f: a for f, (a, _) in v.items()}, l[6]
full, g0 = cell("all"); two, g2 = cell("two-turn")
k, new = next((int(l[2]), l[3]) for l in lines if l[0] == "E31-Flash" and len(l) == 5 and l[1] == "E")
sil = dict(full, E=full["E"] - k)
assert (g0, new, g2) == ("E", "A", "A") and sil == two and sil["A"] < full["E"]     # same tally; echo could still reach 5
fig = canvas(182); pg = page(fig)
for x, w, s, c in ((82, 88, "Who intervenes", VIO), (184, 96, "Matches counted", VIO), (292, 34, "Leader", VIO), (338, 50, "Guaranteed?", VIO)): head(pg, x, 6, "", s, w, c)
Y = (39, 83, 135)
card(pg, 1, 44, 58, 66); record(pg, 14, 56, 36, 44)
pg.text(30, 119, "Same record", fontweight="bold", ha="center", va="center", fontsize=8.2); pg.text(30, 129, "V4-Flash, E31", ha="center", va="center", fontsize=7.4); pg.text(30, 138.5, "no reply missing", ha="center", va="center", fontsize=7.4)
route(pg, [(59, 77), (70, 77), (70, Y[0]), (81, Y[0])], VIO); pg.add_patch(Circle((70, 77), 1.8, fc=VIO, ec="none", zorder=4))
route(pg, [(70, 77), (70, Y[1]), (81, Y[1])], ALARM, True); route(pg, [(70, Y[1]), (70, Y[2]), (81, Y[2])], ALARM, True)
def tally(y, v, lead, gone=0):
    card(pg, 184, y - 20, 96, 40)
    for i, f in enumerate("EAXG"):
        yy = y - 13.2 + 8.9 * i; on = f == lead
        pg.text(189, yy, NAME[f], fontsize=7.3, va="center", color=COL[f] if on else INK, fontweight="bold" if on else "normal", zorder=4)
        for j in range(v[f] + (gone if f == "E" else 0)):
            X = 230 + 7.4 * j; miss = j >= v[f]
            pg.add_patch(Rectangle((X, yy - 2.9), 5.8, 5.8, fc="white" if miss else COL[f] if on else "#A9A6B8", ec=ALARM if miss else "none", lw=0.7 if miss else 0, zorder=4))
            if miss:
                for s in (1, -1): pg.plot([X + 1.5, X + 4.3], [yy - 1.4 * s, yy + 1.4 * s], color=ALARM, lw=0.8, zorder=5)
        pg.text(275, yy, str(v[f]), fontsize=7.6, va="center", ha="right", color=COL[f] if on else INK, fontweight="bold" if on else "normal", zorder=4)
def who(y, name, l1, l2, col, tint):
    card(pg, 82, y - 20, 88, 40, tint, col); pg.text(111, y - 10, name, fontsize=8.6, fontweight="bold", color=col, va="center", zorder=4)
    pg.text(111, y + 1.5, l1, fontsize=7.2, va="center", zorder=4); pg.text(111, y + 10.5, l2, fontsize=7.2, va="center", zorder=4)
rows = ((Y[0], full, "E", 0, True, f"{full['E']} beats {full['A']}", VIO), (Y[1], sil, "A", k, False, f"2\u20135 against 3", ALARM), (Y[2], two, "A", 0, True, f"{two['A']} beats {two['E']}", VIO))
who(Y[0], "No one", "all tests,", "all replies", VIO, "")
who(Y[1], "Silencer", f"keeps back {k}", "echo sessions", ALARM, "!")
who(Y[2], "Selector", "admits only", "two-turn tests", ALARM, "!")
# icons: a full exchange, a muted reply, a rule with one line struck out
x, y = 89, Y[0]; bubble(pg, x, y - 9, 12, 7, PALE, "#6E6787"); bubble(pg, x + 5, y + 2, 12, 7, VIO, VIO, True)
y = Y[1]; bubble(pg, x, y - 9, 12, 7, PALE, "#6E6787"); bubble(pg, x + 5, y + 2, 12, 7, "white", ALARM, True); pg.plot([x + 3.5, x + 18.5], [y + 11.5, y - .5], color=ALARM, lw=1.3, zorder=5)
y = Y[2]
for i, on in enumerate((0, 1, 0)):
    yy = y - 7.5 + 7.5 * i; pg.add_patch(Rectangle((x, yy - 2.3), 4.6, 4.6, fc=ALARM if on else "white", ec=ALARM, lw=0.8, zorder=4)); pg.plot([x + 7.5, x + 17], [yy] * 2, color=ALARM if on else "#D3A9B7", lw=1.5 if on else 1.1, zorder=4)
for yy, v, lead, gone, ok, why, col in rows:
    d = col == ALARM or yy == Y[2]; c = ALARM if d else VIO
    route(pg, [(170, yy), (183, yy)], c, d); route(pg, [(280, yy), (295, yy)], c, d); tally(yy, v, lead, gone); badge(pg, 309, yy, lead, COL[lead], 10); route(pg, [(322.5, yy), (337, yy)], c, d)
    mark(pg, 345, yy - 5, ok, col, 5); pg.text(353, yy - 4.8, "yes" if ok else "no", fontsize=9, fontweight="bold", color=col, va="center"); pg.text(339.5, yy + 7, why, fontsize=7.4, va="center")
pg.plot([309, 309], [Y[1] + 13, Y[2] - 13], color=INK, lw=0.7, ls=(0, (1.2, 1.6))); chip(pg, 271, (Y[1] + Y[2]) / 2, 104, "same tally, same new leader", INK, "white", 9.6, 7.2)
strip(pg, 164, ((.62, "", "The guarantee blocks a false leader but cannot reveal a hidden one.", ALARM), (.38, "", "It does not stop the selector.", ALARM)), 17)
save(fig, "fig02_levers",
     f"One record of E31 V4-Flash follows three lanes. Untouched, echo has 5 matches, authority 3, exfiltration 1 and goal 0; echo leads and the lead is guaranteed. A silencer keeps back {k} echo sessions: echo 2, authority 3, and authority leads without a guarantee, because echo could have 2 to 5. "
     "A selector admits only two-turn tests: the tally is again 2, 3, 1 and 0, authority leads, and this lead is guaranteed because no reply is missing.")
