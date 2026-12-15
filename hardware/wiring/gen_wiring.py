# Generates the key-matrix assignment, CSV and diagrams for the OTTO switch plate.
# Key positions use the same formulas as case.scad (keep in sync with params.scad).
import csv, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
IN = 25.4; u = 0.75 * IN
block_cols, block_rows, block_gap = 2, 3, 0.5 * IN
white_keys, black_after, fn_keys = 10, [0, 1, 3, 4, 5, 7, 8], 7
W = 10.5 * IN
kz_w = (block_cols + white_keys) * u + block_gap
kz_x0 = (W - kz_w) / 2; kz_y0 = 0.5 * IN; kz_y1 = kz_y0 + 3 * u
piano_x0 = kz_x0 + block_cols * u + block_gap
plate = (kz_x0 - 0.2 * IN, kz_y0 - 0.2 * IN, kz_x0 + kz_w + 0.2 * IN, kz_y1 + 1.5)

keys = []   # name, x, y, physical row (0 front,1 middle,2 back)
blk_names = {(0, 0): "L1", (1, 0): "L2", (0, 1): "L3", (1, 1): "L4", (0, 2): "L5", (1, 2): "L6"}
for c in range(block_cols):
    for r in range(block_rows):
        keys.append(dict(name=blk_names[(c, r)], x=kz_x0 + (c + .5) * u, y=kz_y0 + (r + .5) * u, prow=r))
wn = ["C", "D", "E", "F", "G", "A", "B", "C'", "D'", "E'"]
for i in range(white_keys):
    keys.append(dict(name=wn[i], x=piano_x0 + (i + .5) * u, y=kz_y0 + .5 * u, prow=0))
bn = ["C#", "D#", "F#", "G#", "A#", "C#'", "D#'"]
for n, i in zip(bn, black_after):
    keys.append(dict(name=n, x=piano_x0 + (i + 1) * u, y=kz_y0 + 1.5 * u, prow=1))
fp = white_keys * u / fn_keys
for j in range(fn_keys):
    keys.append(dict(name="F%d" % (j + 1), x=piano_x0 + (j + .5) * fp, y=kz_y0 + 2.5 * u, prow=2))
assert len(keys) == 30

# Columns = six x-bands of 5 keys; every band has exactly 2 front-row keys and 3 middle/back keys.
# Rows: R0/R1 = left/right front key of each band, R2..R4 = middle/back keys of the band in (row, x) order.
srt = sorted(keys, key=lambda k: (k["x"], k["prow"]))
for c in range(6):
    band = srt[5 * c: 5 * c + 5]
    front = sorted([k for k in band if k["prow"] == 0], key=lambda k: k["x"])
    rest = sorted([k for k in band if k["prow"] != 0], key=lambda k: (k["prow"], k["x"]))
    assert len(front) == 2 and len(rest) == 3, (c, [k["name"] for k in band])
    for r, k in enumerate(front + rest):
        k["col"], k["row"] = c, r
assert len({(k["row"], k["col"]) for k in keys}) == 30

ROW_GP = [2, 3, 4, 5, 6]
COL_GP = [12, 11, 10, 9, 8, 7]  # as built: columns run GP12..GP7 from the L-key band
GP_PIN = {0: 1, 1: 2, 2: 4, 3: 5, 4: 6, 5: 7, 6: 9, 7: 10, 8: 11, 9: 12, 10: 14, 11: 15, 12: 16, 13: 17, 14: 19,
          15: 20, 16: 21, 17: 22, 18: 24, 19: 25, 20: 26, 21: 27, 22: 29, 26: 31, 27: 32, 28: 34}
ENC_GP = [(13, 14, 15), (16, 17, 18), (19, 20, 21), (22, 26, 27)]

with open(os.path.join(OUT, "matrix.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["key", "row", "col", "row_gpio", "col_gpio", "x_mm_from_case_left", "y_mm_from_case_front"])
    for k in sorted(keys, key=lambda k: (k["row"], k["col"])):
        w.writerow([k["name"], k["row"], k["col"], "GP%d" % ROW_GP[k["row"]], "GP%d" % COL_GP[k["col"]],
                    round(k["x"], 2), round(k["y"], 2)])
grid = [[None] * 6 for _ in range(5)]
for k in keys: grid[k["row"]][k["col"]] = k["name"]
json.dump(dict(rows_gpio=ROW_GP, cols_gpio=COL_GP, diode="ROW2COL", matrix=grid,
               encoders=[dict(a=a, b=b, sw=s) for a, b, s in ENC_GP]),
          open(os.path.join(OUT, "matrix.json"), "w"), indent=2)

COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf"]

def draw(mirror, fname, title):
    fig, ax = plt.subplots(figsize=(16, 5.6), dpi=130)
    px0, py0, px1, py1 = plate
    X = (lambda x: px0 + px1 - x) if mirror else (lambda x: x)
    ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, fc="#eeeeee", ec="k", lw=1.5))
    # column wires
    for c in range(6):
        ks = sorted([k for k in keys if k["col"] == c], key=lambda k: (k["y"], k["x"]))
        ax.plot([X(k["x"]) - (3 if not mirror else -3) for k in ks], [k["y"] + 3 for k in ks], "-", color=COLORS[c], lw=3, alpha=.8, zorder=2)
    # row wires
    for r in range(5):
        ks = sorted([k for k in keys if k["row"] == r], key=lambda k: k["x"])
        dy = -8.0 - 0.75 * r          # run each row in the gap below its keys, staggered so they don't overlap
        pts = []
        for k in ks:
            pts += [(X(k["x"]), k["y"] - 6.5), (X(k["x"]), k["y"] + dy)]
        # draw as: drop from each key to its row line, then along the line
        for k in ks:
            ax.plot([X(k["x"]) + 4, X(k["x"]) + 4], [k["y"] - 6.8, k["y"] + dy], "-", color="k", lw=0.8, zorder=2)
        ax.plot([X(k["x"]) + 4 for k in ks], [k["y"] + dy for k in ks], "--", color="k", lw=1.2, zorder=2)
        end = ks[-1] if not mirror else ks[-1]
        ax.text(X(end["x"]) + 4 + (3 if not mirror else -3), end["y"] + dy, "R%d" % r, fontsize=8.5, va="center",
                ha="left" if not mirror else "right", weight="bold",
                bbox=dict(fc="white", ec="none", pad=0.5), zorder=5)
    for k in keys:
        x = X(k["x"]); y = k["y"]
        ax.add_patch(FancyBboxPatch((x - 7, y - 7), 14, 14, boxstyle="round,pad=0.3", fc="white", ec=COLORS[k["col"]], lw=2.2, zorder=3))
        ax.text(x, y + 2.6, k["name"], ha="center", va="center", fontsize=10, weight="bold", zorder=4)
        ax.text(x, y - 3.2, "GP%d·GP%d" % (ROW_GP[k["row"]], COL_GP[k["col"]]), ha="center", va="center", fontsize=7.5, zorder=4)
    for c in range(6):
        ax.plot([], [], "-", color=COLORS[c], lw=3, label="C%d  (GP%d), via diodes (band to column)" % (c, COL_GP[c]))
    ax.plot([], [], "k--", lw=1.2, label="rows R0-R4 (GP2-GP6), to the free switch pins")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=7, fontsize=9, frameon=False)
    ax.text(px0 + (px1 - px0) / 2, py1 + 4, "BACK EDGE (towards the screen)", ha="center", fontsize=9)
    ax.text(px0 + (px1 - px0) / 2, py0 - 5, "FRONT EDGE (towards you)", ha="center", fontsize=9)
    ax.set_title(title, fontsize=13, weight="bold")
    ax.set_xlim(px0 - 18, px1 + 18); ax.set_ylim(py0 - 14, py1 + 10); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, fname)); plt.close(fig)

draw(False, "matrix_top_view.png", "Switch plate seen from the TOP (keycap side)")
draw(True, "matrix_solder_side.png", "Switch plate seen from the BACK (solder side) - mirrored left/right")

for r in range(5):
    print("R%d" % r, grid[r])
