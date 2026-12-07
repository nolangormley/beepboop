# One-page Letter PDF: solder-side (bottom) view, rows coloured (top half) and columns coloured (bottom half).
import sys, os
src = open(sys.argv[1]).read(); ns = {}
exec(src[:src.index('with open(os.path.join(OUT, "matrix.csv")')], ns)
keys, u, plate, ROW_GP, COL_GP, GP_PIN = ns["keys"], ns["u"], ns["plate"], ns["ROW_GP"], ns["COL_GP"], ns["GP_PIN"]
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
OUT = sys.argv[2]
RC = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e"]; RN = ["red", "blue", "green", "purple", "orange"]
CC = ["#00a3a3", "#8c564b", "#e7298a", "#7a7a00", "#222222", "#e6ab02"]; CN = ["teal", "brown", "pink", "olive", "black", "yellow"]
x0, y0, x1, y1 = plate
fx = lambda x: x0 + x1 - x      # solder side = mirrored

def panel(ax, mode):
    ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="white", ec="#444", lw=1.5))
    if mode == "row":
        for r in range(5):
            ks = sorted([k for k in keys if k["row"] == r], key=lambda k: fx(k["x"]))
            off = (r - 2) * 1.6
            ax.plot([fx(k["x"]) for k in ks], [k["y"] - u * 0.32 + off for k in ks], color=RC[r], lw=4.5, solid_capstyle="round", zorder=3)
    else:
        for c in range(6):
            left = [k for k in keys if k["col"] == c]
            ks = [min(left, key=lambda k: (k["y"], fx(k["x"])))]; left.remove(ks[0])
            while left:   # greedy nearest-neighbour path through the column's keys
                n = min(left, key=lambda k: (fx(k["x"]) - fx(ks[-1]["x"])) ** 2 + (k["y"] - ks[-1]["y"]) ** 2)
                ks.append(n); left.remove(n)
            ax.plot([fx(k["x"]) + u * 0.3 for k in ks], [k["y"] for k in ks], color=CC[c], lw=4.5, solid_capstyle="round", zorder=3)
            for k in ks:   # diode glyph on each key's column tap, black band toward the column wire
                dx, dy = fx(k["x"]) + u * 0.3, k["y"]
                ax.add_patch(Rectangle((dx - 2.6, dy - 1.1), 5.2, 2.2, fc="#c98a5a", ec="#000", lw=0.6, zorder=7))
                ax.add_patch(Rectangle((dx + 1.4, dy - 1.1), 1.2, 2.2, fc="#000", ec="#000", lw=0.6, zorder=8))
    for k in keys:
        x, y = fx(k["x"]), k["y"]
        col = RC[k["row"]] if mode == "row" else CC[k["col"]]
        txt = "#000" if col in ("#e6ab02",) else "white"
        ax.add_patch(FancyBboxPatch((x - 7, y - 7), 14, 14, boxstyle="round,pad=0.4,rounding_size=1.5", fc=col, ec="#000", lw=1, zorder=5))
        ax.text(x, y + 1.7, k["name"], ha="center", va="center", fontsize=12, fontweight="bold", color=txt, zorder=6)
        ax.text(x, y - 3.9, "R%d C%d" % (k["row"], k["col"]), ha="center", va="center", fontsize=7.5, color=txt, zorder=6)
    ax.set_xlim(x0 - 2, x1 + 2); ax.set_ylim(y0 - 3, y1 + 3)

fig = plt.figure(figsize=(11, 8.5))
fig.text(0.04, 0.955, "Key matrix, SOLDER SIDE (bottom of the switch plate, mirrored)", fontsize=16, fontweight="bold")
fig.text(0.04, 0.925, "1N4148 diodes, ROW2COL: black band toward the COLUMN wire. Switch's other pin to the row wire.", fontsize=10.5)
ax1 = fig.add_axes([0.03, 0.49, 0.94, 0.36]); panel(ax1, "row")
fig.text(0.04, 0.885, "ROWS (one wire through the free switch pins)", fontsize=13, fontweight="bold")
for r in range(5):
    fig.patches.append(Rectangle((0.04 + r * 0.16, 0.858), 0.014, 0.018, transform=fig.transFigure, fc=RC[r], ec="#000"))
    fig.text(0.057 + r * 0.16, 0.860, "R%d GP%d (pin %d)" % (r, ROW_GP[r], GP_PIN[ROW_GP[r]]), fontsize=10.5)
ax2 = fig.add_axes([0.03, 0.04, 0.94, 0.36]); panel(ax2, "col")
fig.text(0.04, 0.445, "COLUMNS (one wire through the diode band ends; small brown diode = band side toward the column)", fontsize=13, fontweight="bold")
for c in range(6):
    fig.patches.append(Rectangle((0.04 + c * 0.155, 0.418), 0.014, 0.018, transform=fig.transFigure, fc=CC[c], ec="#000"))
    fig.text(0.057 + c * 0.155, 0.420, "C%d GP%d (pin %d)" % (c, COL_GP[c], GP_PIN[COL_GP[c]]), fontsize=10.5)
fig.text(0.04, 0.015, "BEEPBOOP / DMTR-1 switch plate. Pico pin numbers are physical pins. Encoders: see WIRING.md.", fontsize=9, color="#444")
fig.savefig(os.path.join(OUT, "matrix_solder_side_print.pdf"))
fig.savefig(os.path.join(OUT, "matrix_solder_side_print.png"), dpi=110)
