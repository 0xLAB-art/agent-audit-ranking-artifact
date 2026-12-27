import matplotlib as mpl
mpl.use("Agg")
mpl.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "pdf.fonttype": 42,
                     "svg.fonttype": "none", "axes.linewidth": 0.6})
import csv, pathlib
import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).parent
BLUE, ORANGE, INK = "#0072B2", "#C44E00", "#222222"
def table(name):
    return list(csv.DictReader(open(HERE / "../replay" / name), delimiter="\t"))
def bare(ax, keep=("bottom",)):
    """Remove the spines a reader does not need and thin the ticks."""
    for s in ax.spines: ax.spines[s].set_visible(s in keep)
    ax.tick_params(length=2, width=0.6, pad=2)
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
