"""
Deliverable 1.2 - bend loss vs radius (w = 400 nm), from bend_1_2_run2.txt.
Writes Figures 1.2/fig8_bend_loss_vs_radius.png and bend_loss_clean.csv
"""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 1.2"
OUT.mkdir(exist_ok=True)

N_WATER, Y_HALF = 1.3154, 2.5e-6     # FDE window half-width (from the run log)
C_TE, C_TM = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "savefig.dpi": 300, "figure.dpi": 110,
    "lines.linewidth": 2, "lines.markersize": 6,
})

with open(HERE / "bend_1_2_run2.txt", newline="") as f:
    rows = list(csv.DictReader(f))

data = {"TE": [], "TM": []}
ref = {}
for r in rows:
    R, pol = float(r["radius_um"]), r["pol"]
    if R == 0:
        ref[pol] = (float(r["neff_real"]), float(r["loss_total_dBcm"]))
    else:
        data[pol].append((R, float(r["bend_loss_dBcm"]), float(r["bend_loss_dB_per_90deg"]),
                          float(r["loss_total_dBcm"]), float(r["y_shift_nm"])))

# radiation leaves the bend beyond the caustic r - R = R (neff/n_water - 1);
# if that lies outside the window, the PML cannot absorb it -> value is a lower bound
def window_ok(R_um, pol):
    return R_um * 1e-6 * (ref[pol][0] / N_WATER - 1) < Y_HALF

fig, ax = plt.subplots(figsize=(6.6, 4.5))
FLOOR = 3e-3
for pol, c, mk in (("TE", C_TE, "o"), ("TM", C_TM, "s")):
    d = np.array(data[pol])
    R, bl = d[:, 0], d[:, 1]
    ok = np.array([window_ok(x, pol) for x in R])
    pos = bl > 0
    ax.plot(R[pos], bl[pos], "-", color=c, zorder=2)
    ax.plot(R[pos & ok], bl[pos & ok], mk, color=c, mec="white", mew=1, zorder=3,
            label=f"{pol}$_0$" + ("" if pol == "TE" else ""))
    ax.plot(R[pos & ~ok], bl[pos & ~ok], mk, mfc="white", mec=c, mew=1.4, zorder=3)
    if (~pos).any():
        ax.plot(R[~pos], np.full((~pos).sum(), FLOOR), "v", mfc="white", mec=c, mew=1.4, zorder=3)
    thr = 0.1 * ref[pol][1]
    ax.axhline(thr, color=c, lw=1, ls="--", alpha=0.8)
    ax.text(20.3, thr, f"10% of {pol}$_0$ absorption\n({thr:.1f} dB/cm)", color=INK2, fontsize=7.5, va="center")

ax.axvspan(2.5, 9, color="#fbe3d6", lw=0, zorder=0)
ax.text(5.8, 0.68, "no confined TM$_0$\nmode found\n(R ≤ 8 µm)", ha="center", fontsize=8, color=INK)
ax.annotate("TM$_0$ crosses 10%\njust above 12 µm", (12.1, 6.5), xytext=(13.5, 0.75), fontsize=8.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.text(13.2, FLOOR * 1.6, "TM$_0$: radiation not captured", fontsize=7.5, color=INK2)
ax.set_yscale("log")
ax.set_ylim(FLOOR * 0.6, 60)
ax.set_xlim(2.5, 20.5)
ax.set_xlabel("Bend radius R (µm)")
ax.set_ylabel("Bend (excess) loss (dB/cm)")
ax.set_title("Bend loss vs radius, w = 400 nm", loc="left", fontweight="bold", color=INK)
ax.plot([], [], "o", mfc="white", mec=INK2, mew=1.4, label="open: lower bound")
ax.legend(loc="lower left", fontsize=8, bbox_to_anchor=(0.0, 0.02))
fig.text(0.01, 0.005,
         "Suspended Si strip 400 × 220 nm in water, λ = 1550 nm, FDE bent-waveguide solver with PML.\n"
         "Bend loss = total loss − straight loss (TE$_0$ 20.3, TM$_0$ 64.8 dB/cm). R < 3 µm not possible with a ±2.5 µm window.",
         fontsize=7.2, color=INK2)
fig.tight_layout(rect=(0, 0.06, 0.86, 1))
fig.savefig(OUT / "fig8_bend_loss_vs_radius.png")
plt.close(fig)

with open(OUT / "bend_loss_clean.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["pol", "radius_um", "total_loss_dB_per_cm", "bend_loss_dB_per_cm", "bend_loss_dB_per_90deg",
                 "mode_shift_outward_nm", "radiation_inside_window"])
    for pol in ("TE", "TM"):
        for R, bl, bl90, tot, ys in data[pol]:
            wr.writerow([pol, R, f"{tot:.2f}", f"{bl:.4f}", f"{bl90:.2e}", f"{ys:.1f}",
                         "yes" if window_ok(R, pol) else "no (lower bound)"])
print("saved to", OUT)

