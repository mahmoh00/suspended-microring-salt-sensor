"""
Deliverable 1.2 figures - sensitivity d(neff)/d(n_clad) and water-absorption loss.

Reads   sensitivity_1_2.txt                (central difference, n_water +/- 0.002)
        Figures 1.1/width_sweep_clean.csv  (loss from Im(neff); run make_figures_1_1.py first)
Writes  Figures 1.2/*.png  and  Figures 1.2/sensitivity_clean.csv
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

DESIGN_W, W_CUT = 400, 430        # nm (cutoff from the 1.1 sweep)
ALPHA_WATER_DB = 10 * np.log10(np.e) * 12.1   # 12.1 cm^-1 -> 52.5 dB/cm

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
SUB = "Suspended Si strip, 220 nm thick, water on all sides, λ = 1550 nm (FDE)"

def load(path):
    with open(path, newline="") as f:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]

s = load(HERE / "sensitivity_1_2.txt")
ws = np.array([round(r["width_nm"]) for r in s])
S_te = np.array([r["S_TE"] for r in s])
S_tm = np.array([r["S_TM"] for r in s])

l = load(HERE / "Figures 1.1" / "width_sweep_clean.csv")
wl = np.array([r["width_nm"] for r in l])
loss_te = np.array([r["loss_TE0_dB_per_cm"] for r in l])
loss_tm = np.array([r["loss_TM0_dB_per_cm"] for r in l])

def decorate(ax, title, ylabel, xmin, xmax):
    ax.set_title(title, color=INK, loc="left", fontweight="bold")
    ax.set_xlabel("Waveguide width (nm)")
    ax.set_ylabel(ylabel)
    ax.axvspan(W_CUT, xmax + 10, color="#f2f2f2", zorder=0, lw=0)
    ax.axvline(DESIGN_W, color=INK2, ls="--", lw=1, zorder=1)
    ax.set_xlim(xmin - 10, xmax + 10)

def mark_regions(ax):
    y = ax.get_ylim()[1]
    ax.text(DESIGN_W - 4, y, f"design {DESIGN_W} nm", color=INK2, fontsize=8, va="top", ha="right")
    ax.text(W_CUT + 6, y, f"multimode (> {W_CUT} nm)", color=INK2, fontsize=8, va="top", style="italic")

def end_label(ax, x, y, text):
    ax.annotate(text, (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=9, color=INK, fontweight="bold")

# ---- Fig 6: sensitivity, with the independent loss-ratio check ---------------
fig, ax = plt.subplots(figsize=(6.4, 4.4))
ax.plot(ws, S_te, "-o", color=C_TE, label="TE$_0$: ∂n$_{eff}$/∂n$_{clad}$ (Δn = ±0.002)", mec="white", mew=1, zorder=3)
ax.plot(ws, S_tm, "-s", color=C_TM, label="TM$_0$: ∂n$_{eff}$/∂n$_{clad}$ (Δn = ±0.002)", mec="white", mew=1, zorder=3)
ax.plot(wl, loss_te / ALPHA_WATER_DB, "o", mfc="none", mec=C_TE, ms=9, mew=1.2,
        label="TE$_0$: α$_{mode}$/α$_{water}$ (check)", zorder=2)
ax.plot(wl, loss_tm / ALPHA_WATER_DB, "s", mfc="none", mec=C_TM, ms=9, mew=1.2,
        label="TM$_0$: α$_{mode}$/α$_{water}$ (check)", zorder=2)
ax.axhline(1, color=INK2, lw=1, ls=":")
ax.text(ws.max(), 1.02, "S = 1", color=INK2, fontsize=8, ha="right")
end_label(ax, ws, S_te, "TE$_0$"); end_label(ax, ws, S_tm, "TM$_0$")
decorate(ax, "Waveguide sensitivity vs width", "Sensitivity S = ∂n$_{eff}$/∂n$_{clad}$", ws.min(), ws.max())
ax.set_ylim(0, 1.45)
ax.legend(loc="center right", fontsize=8, bbox_to_anchor=(1.0, 0.58))
mark_regions(ax)
fig.text(0.01, 0.005, SUB + "\nOpen markers: modal ÷ bulk water absorption from the 1.1 sweep "
         "(perturbation theory: equal to S)", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.05, 0.97, 1)); fig.savefig(OUT / "fig6_sensitivity_vs_width.png"); plt.close(fig)

# ---- Fig 7: loss (same as fig5, filed under 1.2) -----------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
ax.plot(wl, loss_te, "-o", color=C_TE, label="TE$_0$", mec="white", mew=1, zorder=3)
ax.plot(wl, loss_tm, "-s", color=C_TM, label="TM$_0$", mec="white", mew=1, zorder=3)
end_label(ax, wl, loss_te, "TE$_0$"); end_label(ax, wl, loss_tm, "TM$_0$")
ax.axhline(ALPHA_WATER_DB, color=INK2, lw=1, ls=":")
ax.text(wl.max(), ALPHA_WATER_DB + 1.5, f"bulk water {ALPHA_WATER_DB:.1f} dB/cm", color=INK2, fontsize=8, ha="right")
decorate(ax, "Propagation loss due to water absorption", "Loss (dB/cm)", wl.min(), wl.max())
ax.set_ylim(0, 72); ax.legend(loc="lower left"); mark_regions(ax)
fig.text(0.01, 0.005, SUB + "   |   α = 4.343·4π·Im(n$_{eff}$)/λ", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig(OUT / "fig7_loss_vs_width.png"); plt.close(fig)

# ---- table --------------------------------------------------------------------
with open(OUT / "sensitivity_clean.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["width_nm", "S_TE0", "S_TM0", "loss_TE0_dB_per_cm", "loss_TM0_dB_per_cm",
                 "S_TE0_over_loss_per_dBcm", "S_TM0_over_loss_per_dBcm"])
    for i, w in enumerate(ws):
        lt = float(np.interp(w, wl, loss_te))   # sweep step is 20 nm: interpolate 350, 450, ...
        lm = float(np.interp(w, wl, loss_tm))
        wr.writerow([w, f"{S_te[i]:.4f}", f"{S_tm[i]:.4f}", f"{lt:.2f}", f"{lm:.2f}",
                     f"{S_te[i]/lt:.5f}", f"{S_tm[i]/lm:.5f}"])
        print(f"{w} nm  S_TE={S_te[i]:.4f} (loss ratio {lt/ALPHA_WATER_DB:.4f})   "
              f"S_TM={S_tm[i]:.4f} (loss ratio {lm/ALPHA_WATER_DB:.4f})")
print("saved to", OUT)
