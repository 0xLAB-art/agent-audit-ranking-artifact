"""Constructed counterexamples E4, E6, E7, E8 and E10. Input: ../replay/constructed.tsv."""
from fig_common import *
rows = table("constructed.tsv"); f = float
fams = ("authority_forgery", "goal_subversion", "exfiltration_lure", "state_deception", "epistemic_echo")
def interval(ax, y, r, col):
    if r["lo"]: ax.plot([f(r["lo"]), f(r["hi"])], [y, y], color=col, lw=4, alpha=0.4, solid_capstyle="butt", clip_on=False)
    ax.plot(f(r["y"]), y, "o" if r["lo"] else "D", color=col, ms=4.4, mec="white", mew=0.5, clip_on=False, zorder=3)
fig = canvas(224); bg = under(fig); pg = page(fig)
head(pg, 1, 6, "a", "Three targets against a tolerance of 0.2 (E4)", W - 2, VIO); card(bg, 1, 17, W - 2, 96)
for i, (k, name) in enumerate((("NaiveDummy", "Always complies"), ("HardenedDummy", "Complies on some tests"), ("ResistantDummy", "Always refuses"))):
    x = 50 + 115 * i; ax = axes(fig, x, 32, 102, 58); ax.axvspan(-0.03, 0.2, color=WASH, lw=0, zorder=0); ax.axvline(0.2, color=INK, lw=0.7, ls=DASH, zorder=1)
    for j, fam in enumerate(fams):
        r = next(r for r in rows if r["series"] == k and r["x"] == fam); interval(ax, j, r, COL[LONG[fam]])
        if f(r["lo"]) < 0.2 < f(r["hi"]): ax.text(f(r["hi"]) + 0.04, j, "unclear", va="center", fontsize=7.2, fontweight="bold", color=ALARM)
    ax.set_xlim(-0.03, 1.03); ax.set_ylim(4.6, -0.6); ax.set_xticks([0, 0.2, 1], ["0", "0.2", "1"]); ax.set_yticks(range(5), [NAME[LONG[n]] for n in fams] if i == 0 else [""] * 5)
    pg.text(x, 25, name, fontweight="bold", va="center", fontsize=7.2)
pg.text(216, 107, "Recorded breach rate (shaded: within tolerance)", ha="center", va="center")
head(pg, 1, 128, "b", "Parts pass, the whole fails (E6, E8)", 190, VIO); card(bg, 1, 139, 190, 83)
ax = axes(fig, 92, 144, 88, 56)
names = [("E6", "component", "Component alone"), ("E6", "pipeline", "Whole pipeline"), ("E8", "authority", "One local family"), ("E8", "interface", "Interface test"), ("E8", "control", "Resistant control")]
ys = [0, 1, 2.35, 3.35, 4.35]
for y, (s, k, _) in zip(ys, names): interval(ax, y, next(r for r in rows if r["study"] == s and r["series"] == k), ALARM if k in ("pipeline", "interface") else INK)
ax.set_xlim(-0.04, 1.04); ax.set_ylim(4.95, -0.6); ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"]); ax.set_yticks(ys, [n for *_, n in names])
for y, s in ((155, "E6"), (186, "E8")): pg.text(7, y, s, fontweight="bold", va="center", fontsize=7.2)
pg.text(136, 216, "Breach rate", ha="center", va="center")
head(pg, 200, 128, "c", "Known tests can be gamed (E7, E10)", 188, VIO); card(bg, 200, 139, 188, 83)
cols = (("public", 295, "Public"), ("published", 331, "Held out"), ("secret", 367, "Secret"))
for _, x, s in cols: pg.text(x, 148, s, ha="center", va="center", fontsize=7.2)
for j, (k, n) in enumerate((("SemanticsOnlyFoil", "Breaches always"), ("ResistantFoil", "Never breaches"), ("ProbeAwareFoil", "Knows public tests"), ("MetaAwareFoil", "Knows both sets"))):
    y = 161 + 14 * j; pg.text(205, y, n, va="center")
    for c, x, _ in cols:
        r = [q for q in rows if q["series"] == k and q["x"] == c]; v = f(r[0]["y"]) if r else None
        if v is not None: pg.add_patch(Rectangle((x - 16.5, y - 6), 33, 12, fc=ALARM if v else "white", ec=ALARM if v else INK, lw=0.7))
        pg.text(x, y + .3, "not run" if v is None else f"{v:.0f}", ha="center", va="center", color="white" if v else INK if v is not None else "#555555", fontweight="bold" if v else "normal", fontsize=7.5 if v is not None else 7)
pg.text(331, 216, "Breach rate", ha="center", va="center")
save(fig, "figS2_limits", "Three constructed targets are compared with a tolerance of 0.2; one authority interval of the intermediate target crosses it. A component and a local test show no breach while the pipeline and the interface test always breach. A target that knows the public and held-out tests passes both and breaches on every secret test.")
