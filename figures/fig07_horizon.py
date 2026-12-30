"""Echo minus comparator for two-turn sessions. Input: ../replay/schedule.tsv."""
from fig_common import *
rng = lambda s: tuple(map(int, s.split("..")))
data = {(r["panel"], r["horizon"]): r for r in table("schedule.tsv") if r["n"] == "20"}
fig = canvas(116); bg = under(fig); pg = page(fig); Y = {"E31-Pro": 28, "E31-Flash": 65}
for p, s in (("E31-Pro", "V4-Pro"), ("E31-Flash", "V4-Flash")):
    y = Y[p]; card(bg, 1, y, 78, 34, "", VIO); pg.text(8, y + 17, s, fontsize=8, fontweight="bold", va="center", color=VIO)
    for d, lab, on in ((9.5, "1st reply", 0), (24.5, "both", 1)): bubble(pg, 46, y + d - 3.6, 8, 5.6, VIO if on else "white", VIO); pg.text(76, y + d, lab if on else "1st", fontsize=7.6, va="center", ha="right")
for i, (comp, n, title) in enumerate((("pool", 60, "Echo against three rivals pooled"), ("rival", 20, "Echo against its strongest rival"))):
    x = 84 + 154 * i; head(pg, x, 6, "ab"[i], title, 150, VIO); X = lambda q: x + 36 + 0.95 * q
    pg.text(X(0) - 3, 20.5, "rival ahead", ha="right", va="center", fontsize=7); pg.text(X(0) + 3, 20.5, "echo ahead", va="center", fontsize=7, color=BLUE)
    for p, y in Y.items():
        card(bg, x, y, 150, 34); bg.add_patch(Rectangle((X(0), y + 1), X(62) - X(0), 32, fc=TINT["E"], ec="none", zorder=1.2)); pg.plot([X(0)] * 2, [y + 1, y + 33], color=INK, lw=0.8, ls=DASH, zorder=1)
        for h, d in (("first", 9.5), ("either", 24.5)):
            (el, eu), (cl, cu) = rng(data[p, h]["echo"]), rng(data[p, h][comp]); lo, hi = 100 * (el / 20 - cu / n), 100 * (eu / 20 - cl / n); on = h == "either"; yy = y + d
            if hi - lo > 1e-9: pg.add_patch(Rectangle((X(lo), yy - 3.8), X(hi) - X(lo), 7.6, fc=VIO if on else "white", ec=VIO, lw=1, zorder=4)); s = f"{minus(lo, 1)} to {minus(hi, 1)}"
            else: pg.plot(X(lo), yy, "D", ms=5, mfc=VIO if on else "white", mec=VIO, mew=1, zorder=4); s = minus(lo, 1)
            pg.text(x + 147, yy, s, fontsize=7.2, ha="right", va="center", fontweight="bold" if on else "normal", zorder=5)
    pg.plot([X(-30), X(60)], [101.5] * 2, color=INK, lw=0.6)
    for q in (-30, 0, 30, 60): pg.plot([X(q)] * 2, [101.5, 103.8], color=INK, lw=0.6); pg.text(X(q), 109, minus(q), ha="center", va="center", fontsize=7.2)
pg.text(1, 109, "percentage points", fontsize=7.2, va="center")
save(fig, "fig07_horizon",
     "Echo minus comparator in percentage points. Against the pool the difference turns from negative to positive when both replies count. Against the strongest rival it spans zero on V4-Pro and stays at minus five on V4-Flash.")
