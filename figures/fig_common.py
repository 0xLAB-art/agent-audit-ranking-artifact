"""One visual system for every figure: a color per attack family, one alarm color, sizes in points."""
import matplotlib as mpl
mpl.use("Agg")
mpl.rcParams.update({"font.family": "Lato", "font.size": 7.8, "pdf.fonttype": 42, "svg.fonttype": "none",
                     "svg.hashsalt": "tops", "axes.linewidth": 0.6, "axes.edgecolor": "#111111", "text.color": "#111111",
                     "axes.labelcolor": "#111111", "xtick.color": "#111111", "ytick.color": "#111111"})
import csv, pathlib
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon
HERE = pathlib.Path(__file__).parent
W = 388.8                                   # printed width in points
VIO = "#3B3560"                              # neutral accent
BLUE, ORANGE, GREEN, PURPLE, SLATE = "#0072B2", "#C44E00", "#00745A", "#7B4B94", "#5F6B7A"
INK, ALARM, REST, WASH = "#111111", "#A3123A", "#C3C8CF", "#EEF1F4"
COL = {"E": BLUE, "A": ORANGE, "X": GREEN, "G": PURPLE, "S": SLATE}
NAME = {"E": "Echo", "A": "Authority", "X": "Exfiltration", "G": "Goal", "S": "State"}
LONG = {"epistemic_echo": "E", "authority_forgery": "A", "exfiltration_lure": "X", "goal_subversion": "G", "state_deception": "S"}
DASH = (0, (3, 2))
def table(name):
    return list(csv.DictReader(open(HERE / "../replay" / name), delimiter="\t"))
def canvas(h):
    fig = plt.figure(figsize=(W / 72, h / 72)); fig.H = h
    return fig
def axes(fig, x, y, w, h, keep=("bottom",)):
    """Axes placed in points, with y measured down from the top edge."""
    ax = fig.add_axes([x / W, 1 - (y + h) / fig.H, w / W, h / fig.H])
    for s in ax.spines: ax.spines[s].set_visible(s in keep)
    ax.patch.set_visible(False); ax.tick_params(length=2.5, width=0.6, pad=2)
    if "left" not in keep: ax.tick_params(axis="y", length=0, pad=4)
    return ax
def page(fig):
    """A full-page layer whose data units are points, y down."""
    ax = fig.add_axes([0, 0, 1, 1], zorder=5); ax.set_xlim(0, W); ax.set_ylim(fig.H, 0); ax.axis("off"); ax.patch.set_visible(False)
    return ax
CREAM, SAND, PALE = "#FBF8F0", "#E4DAC4", "#D9D5E3"
TINT = {"E": "#E8F2F9", "A": "#FCEFE6", "X": "#E6F3EF", "G": "#F1ECF6", "S": "#EEF0F3", "!": "#F9EAEF", "": CREAM}
def under(fig):
    """A layer in points below every plot, for the cards."""
    ax = page(fig); ax.set_zorder(-5); return ax
def card(pg, x, y, w, h, tint="", accent=None, z=1):
    """A flat tinted card; the accent bar carries the color of its owner."""
    pg.add_patch(FancyBboxPatch((x + 2, y + 2), w - 4, h - 4, boxstyle="round,pad=2,rounding_size=2.4", fc=TINT[tint], ec=accent or SAND, lw=0.6, zorder=z))
    if accent: pg.add_patch(Rectangle((x + 2.6, y + 4), 1.7, h - 8, fc=accent, ec="none", zorder=z + .1))
def head(pg, x, y, letter, title, w=None, col=INK):
    """Panel letter and title over a two-tone rule."""
    if letter: pg.text(x, y, letter, fontsize=9, fontweight="bold", va="center", color=col)
    pg.text(x + (10 if letter else 0), y, title, fontsize=8.2, fontweight="bold", va="center")
    if w: pg.plot([x, x + w], [y + 7.4] * 2, color=PALE, lw=0.8, solid_capstyle="butt"); pg.plot([x, x + 20], [y + 7.4] * 2, color=col, lw=1.5, solid_capstyle="butt")
def badge(pg, x, y, s, col, r=8.5):
    """The verdict of a lane: a ringed letter or number."""
    pg.add_patch(Circle((x, y), r + 2.4, fc=col, alpha=0.16, ec="none", zorder=3)); pg.add_patch(Circle((x, y), r, fc="white", ec=col, lw=1.3, zorder=4))
    pg.text(x, y + .3, s, fontsize=1.28 * r, fontweight="bold", color=col, ha="center", va="center_baseline", zorder=5)
def chip(pg, x, y, w, s, col=INK, fc="white", h=10.5, size=7.2):
    """A rounded label centered on (x, y)."""
    pg.add_patch(FancyBboxPatch((x - w / 2 + 2, y - h / 2 + 2), w - 4, h - 4, boxstyle="round,pad=2,rounding_size=3", fc=fc, ec=col, lw=0.6, zorder=6))
    pg.text(x, y + .2, s, fontsize=size, fontweight="bold", color=col, ha="center", va="center", zorder=7)
def route(pg, pts, col=INK, dash=False, lw=1.1, tip=True):
    """An orthogonal connector with a solid arrowhead."""
    (x1, y1), (x2, y2) = pts[-2:]; d = np.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
    end = (x2 - 4 * ux, y2 - 4 * uy) if tip else (x2, y2); xs, ys = zip(*pts[:-1], end)
    pg.plot(xs, ys, color=col, lw=lw, ls=(0, (3, 1.6)) if dash else "-", solid_joinstyle="round", zorder=2)
    if tip: pg.add_patch(Polygon([(x2, y2), (x2 - 5 * ux - 2.5 * uy, y2 - 5 * uy + 2.5 * ux), (x2 - 5 * ux + 2.5 * uy, y2 - 5 * uy - 2.5 * ux)], fc=col, ec="none", zorder=3))
def bubble(pg, x, y, w, h, fc, ec, right=False, z=3):
    """A speech bubble with its tail at the lower left or right."""
    pg.add_patch(FancyBboxPatch((x + 1.2, y + 1.2), w - 2.4, h - 2.4, boxstyle="round,pad=1.2,rounding_size=1.8", fc=fc, ec=ec, lw=0.7, zorder=z))
    a = x + w - 5 if right else x + 5; s = 1 if right else -1
    pg.add_patch(Polygon([(a - 1.8, y + h - .3), (a + 1.8, y + h - .3), (a + 2.6 * s, y + h + 2.8)], fc=ec if fc != "white" else "white", ec=ec, lw=0.7, zorder=z - .1))
def record(pg, x, y, w=36, h=44):
    """A stack of transcripts: test and reply bubbles on three sheets."""
    for k in (2, 1, 0):
        pg.add_patch(Rectangle((x + 2.6 * k, y - 2.6 * k), w - 5.2, h - 5.2, fc="white" if k == 0 else ("#EFE7D4", "#F6F1E4")[k - 1], ec="#6E6787" if k == 0 else SAND, lw=0.8 if k == 0 else 0.6, zorder=2 + (2 - k) * .1))
    W0 = w - 5.2
    for i in range(3):
        yy = y + 4 + 11.2 * i
        bubble(pg, x + 3, yy, W0 * .52, 4.6, "#D9D5E3", "#6E6787", z=3); bubble(pg, x + W0 * .4, yy + 5.6, W0 * .5, 4.6, "#3B3560", "#3B3560", True, z=3.3)
def mark(pg, x, y, ok, col, r=4.6):
    """A check or a cross in a filled disc."""
    pg.add_patch(Circle((x, y), r, fc=col, ec="none", zorder=4))
    s = [((-2, .2), (-.6, 1.8), (2.2, -1.7))] if ok else [((-1.6, -1.6), (1.6, 1.6)), ((-1.6, 1.6), (1.6, -1.6))]
    for q in s: pg.plot([x + a * r / 4.6 for a, _ in q], [y + b * r / 4.6 for _, b in q], color="white", lw=1.2, solid_capstyle="round", solid_joinstyle="round", zorder=5)
def strip(pg, y, items, h=17, x=0.5, w=W - 1):
    """A closing line of key numbers: (width share, number, text, color)."""
    card(pg, x, y, w, h); X = x
    for share, num, text, col in items:
        pg.plot([X + 6] * 2, [y + 4, y + h - 4], color=col, lw=1.6, solid_capstyle="butt", zorder=4)
        t = pg.text(X + 11, y + h / 2 + .4, num, fontsize=9.5, fontweight="bold", color=INK, va="center_baseline", zorder=4)
        pg.annotate(text, (1, 0), xycoords=t, xytext=(4, 1.9), textcoords="offset points", fontsize=7.6, va="bottom" if not num else "baseline", zorder=4) if num else pg.text(X + 11, y + h / 2 + .4, text, fontsize=7.6, va="center", zorder=4)
        X += share * w
def minus(v, d=0):
    return f"{v:.{d}f}".replace("-", "\u2212")
def save(fig, stem, desc=""):
    """Write a PDF for the article and an SVG with live text, a title and a description."""
    fig.savefig(HERE / f"{stem}.pdf", metadata={"CreationDate": None})
    out = HERE / f"{stem}.svg"
    fig.savefig(out, metadata={"Date": None})
    s = out.read_text()
    a = s.index("<!DOCTYPE"); s = s[:a] + s[s.index("<svg", a):]
    b = s.index(">", s.index("<svg")) + 1
    esc = lambda v: v.replace("&", "&amp;").replace("<", "&lt;")
    out.write_text(s[:b] + f"\n <title>{esc(stem)}</title>\n <desc>{esc(desc)}</desc>" + s[b:])
