# Row-coloured matrix diagrams (solder side + top view). Reuses the key layout from gen_wiring.py.
import sys, os
src = open(sys.argv[1]).read()
ns = {}
exec(src[:src.index('with open(os.path.join(OUT, "matrix.csv")')], ns)
keys, u, plate, ROW_GP, COL_GP, GP_PIN = ns["keys"], ns["u"], ns["plate"], ns["ROW_GP"], ns["COL_GP"], ns["GP_PIN"]
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
OUT = sys.argv[2]
RC = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e"]   # R0..R4
RN = ["red", "blue", "green", "purple", "orange"]
x0, y0, x1, y1 = plate

def draw(mirror, fname, title):
    fx = (lambda x: x0 + x1 - x) if mirror else (lambda x: x)
    fig, ax = plt.subplots(figsize=(16, 8.2), dpi=130)
    ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#f4f2ee", ec="#999", lw=1.5))
    # column bands
    for c in range(6):
        ks = [k for k in keys if k["col"] == c]
        xs = [fx(k["x"]) for k in ks]
        lo, hi = min(xs) - u * 0.47, max(xs) + u * 0.47
        ax.add_patch(Rectangle((lo, y0 + 1), hi - lo, y1 - y0 - 2, fc="#000" if c % 2 else "#fff", alpha=0.09, ec="#888", ls="--", lw=1))
        ax.text((lo + hi) / 2, y0 - 4, "C%d  GP%d (pin %d)" % (c, COL_GP[c], GP_PIN[COL_GP[c]]), ha="center", va="top", fontsize=12, color="#444")
    # row wires: through the keys in column order, slightly offset so they sit where the diodes are
    for r in range(5):
        ks = sorted([k for k in keys if k["row"] == r], key=lambda k: fx(k["x"]))
        off = (r - 2) * 1.6
        pts = [(fx(k["x"]), k["y"] - u * 0.32 + off) for k in ks]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=RC[r], lw=5, solid_capstyle="round", zorder=3)
    for k in keys:
        x, y, r = fx(k["x"]), k["y"], k["row"]
        ax.add_patch(FancyBboxPatch((x - 7, y - 7), 14, 14, boxstyle="round,pad=0.4,rounding_size=1.5",
                                    fc=RC[r], ec="#222", lw=1.2, alpha=0.9, zorder=5))
        ax.text(x, y + 1.6, k["name"], ha="center", va="center", fontsize=15, fontweight="bold", color="white", zorder=6)
        ax.text(x, y - 3.8, "R%d C%d" % (r, k["col"]), ha="center", va="center", fontsize=9.5, color="white", zorder=6)
    # legend
    lx = x0; ly = y1 + 8
    for r in range(5):
        ax.add_patch(Rectangle((lx + r * 50, ly), 8, 6, fc=RC[r], ec="#222"))
        ax.text(lx + r * 50 + 10, ly + 3, "R%d %s  GP%d (pin %d)" % (r, RN[r], ROW_GP[r], GP_PIN[ROW_GP[r]]), va="center", fontsize=12)
    ax.text(x0, ly + 16, title, fontsize=17, fontweight="bold")
    note = ("ROW2COL: column wire joins the diode band ends (1N4148, black band toward the column); row wire joins the free switch pins. "
            "Columns are the dashed bands. Take each wire to the Pico from wherever is closest.")
    ax.text(x0, y0 - 12, note, fontsize=11, va="top", color="#333")
    ax.set_xlim(x0 - 4, x1 + 4); ax.set_ylim(y0 - 20, y1 + 30)
    fig.savefig(os.path.join(OUT, fname), bbox_inches="tight", facecolor="white")
    plt.close(fig)

draw(True, "matrix_rows_solder_side.png", "SOLDER SIDE (back of plate, mirrored): rows by colour")
draw(False, "matrix_rows_top_view.png", "TOP VIEW (keycap side): rows by colour")
