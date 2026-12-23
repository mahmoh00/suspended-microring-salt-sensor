"""
Deliverable 1.1 figures - suspended Si strip waveguide (220 nm) in water, 1550 nm.

Reads   width_sweep.txt  (Lumerical width sweep, 300-700 nm)
        width_300.txt    (re-run of the 300 nm point; the sweep's first row was spurious)
Writes  Figures 1.1/*.png  and  Figures 1.1/width_sweep_clean.csv
"""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 1.1"
OUT.mkdir(exist_ok=True)

N_WATER = 1.3154
DESIGN_W = 400  # nm

# ---- palette (validated categorical slots 1-3) + inks -------------------------
C_TE, C_TM, C_HO = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "savefig.dpi": 300, "figure.dpi": 110,
    "lines.linewidth": 2, "lines.markersize": 5,
})

# ---- load data ----------------------------------------------------------------
with open(HERE / "width_sweep.txt", newline="") as f:
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]

with open(HERE / "width_300.txt", newline="") as f:
    m300 = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
te300 = next(m for m in m300 if m["TE_fraction"] > 0.5)
tm300 = next(m for m in m300 if m["TE_fraction"] <= 0.5)
guided300 = sum(m["neff_real"] > N_WATER for m in m300)

for r in rows:
    r["width_nm"] = round(r["width_nm"])
    if r["width_nm"] == 300:          # replace the spurious first row
        r.update(neff_TE=te300["neff_real"], ng_TE=te300["ng"], loss_TE_dBcm=te300["loss_dBcm"],
                 fwater_TE=te300["fwater"], neff_TM=tm300["neff_real"], ng_TM=tm300["ng"],
                 loss_TM_dBcm=tm300["loss_dBcm"], fwater_TM=tm300["fwater"],
                 n_guided=guided300, neff_mode3=0.0)

col = lambda k: np.array([r[k] for r in rows])
w = col("width_nm")
neff_te, neff_tm = col("neff_TE"), col("neff_TM")
ng_te, ng_tm = col("ng_TE"), col("ng_TM")
loss_te, loss_tm = col("loss_TE_dBcm"), col("loss_TM_dBcm")
fw_te, fw_tm = col("fwater_TE") * 100, col("fwater_TM") * 100
n_guided = col("n_guided").astype(int)
n3 = col("neff_mode3")

# higher-order mode (TE1): it is the 3rd mode only until it overtakes TM0;
# from then on the "mode 3" column is TM0 itself -> keep only the true TE1 points
ho = (n3 > N_WATER) & (np.abs(n3 - neff_tm) > 1e-6)
w_ho, n_ho = w[ho], n3[ho]

# cutoff: linear extrapolation of the first two TE1 points down to n_water
(w1, w2), (n1, n2) = w_ho[:2], n_ho[:2]
w_cut = w1 - (n1 - N_WATER) * (w2 - w1) / (n2 - n1)
last_sm = w[n_guided == 2].max()
first_mm = w[n_guided >= 3].min()

def decorate(ax, title, ylabel):
    ax.set_title(title, color=INK, loc="left", fontweight="bold")
    ax.set_xlabel("Waveguide width (nm)")
    ax.set_ylabel(ylabel)
    ax.axvspan(w_cut, w.max() + 10, color="#f2f2f2", zorder=0, lw=0)
    ax.axvline(DESIGN_W, color=INK2, ls="--", lw=1, zorder=1)
    ax.set_xlim(w.min() - 10, w.max() + 10)

def mark_regions(ax):
    y = ax.get_ylim()[1]
    ax.text(DESIGN_W - 4, y, f"design {DESIGN_W} nm", color=INK2, fontsize=8, va="top", ha="right")
    ax.text(w_cut + 6, y, f"multimode (> {w_cut:.0f} nm)", color=INK2, fontsize=8, va="top", style="italic")

def end_label(ax, x, y, text, color):
    ax.annotate(text, (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=9, color=INK, fontweight="bold")

def two_series(ax, y_te, y_tm):
    ax.plot(w, y_te, "-o", color=C_TE, label="TE$_0$", zorder=3, mec="white", mew=1)
    ax.plot(w, y_tm, "-s", color=C_TM, label="TM$_0$", zorder=3, mec="white", mew=1)
    end_label(ax, w, y_te, "TE$_0$", C_TE)
    end_label(ax, w, y_tm, "TM$_0$", C_TM)
    ax.legend(loc="best")

SUB = "Suspended Si strip, 220 nm thick, water on all sides, λ = 1550 nm (FDE)"

# ---- Fig 1: n_eff -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
two_series(ax, neff_te, neff_tm)
ax.axhline(N_WATER, color=INK2, lw=1, ls=":")
ax.text(w.min(), N_WATER + 0.02, f"n$_{{water}}$ = {N_WATER}", color=INK2, fontsize=8)
decorate(ax, "Effective index vs width", "Effective index n$_{eff}$")
ax.set_ylim(1.2, None); mark_regions(ax)
fig.text(0.01, 0.005, SUB, fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig(OUT / "fig1_neff_vs_width.png"); plt.close(fig)

# ---- Fig 2: n_g ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
two_series(ax, ng_te, ng_tm)
decorate(ax, "Group index vs width", "Group index n$_g$")
mark_regions(ax)
fig.text(0.01, 0.005, SUB, fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig(OUT / "fig2_ng_vs_width.png"); plt.close(fig)

# ---- Fig 3: power fraction in water ------------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
two_series(ax, fw_te, fw_tm)
decorate(ax, "Fraction of modal power in water", "Power in water (%)")
ax.set_ylim(0, 100); mark_regions(ax)
fig.text(0.01, 0.005, SUB + "   |   power = ∫Re(E×H*)·x̂ outside the core / total",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig(OUT / "fig3_power_in_water.png"); plt.close(fig)

# ---- Fig 4: single-mode condition (two panels, shared x) ----------------------
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.6), sharex=True,
                             gridspec_kw={"height_ratios": [3, 2]})
a1.plot(w_ho, n_ho, "-D", color=C_HO, label="1st higher-order mode (TE$_1$)", mec="white", mew=1, zorder=3)
a1.plot([w_cut, w1], [N_WATER, n1], ":", color=C_HO, lw=1.5)
a1.axhline(N_WATER, color=INK2, lw=1, ls=":", label=f"n$_{{water}}$ = {N_WATER} (guidance limit)")
a1.plot([w_cut], [N_WATER], "o", color=INK, ms=6, zorder=4)
a1.annotate(f"cutoff ≈ {w_cut:.0f} nm", (w_cut, N_WATER), xytext=(-8, 18), textcoords="offset points",
            ha="right", fontsize=9, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
decorate(a1, "Single-mode condition", "n$_{eff}$ of TE$_1$")
a1.set_xlabel(""); a1.legend(loc="upper left", fontsize=8.5)
a1.set_ylim(1.29, n_ho.max() + 0.04)

a2.step(w, n_guided, where="mid", color=INK, lw=1.8)
a2.plot(w, n_guided, "o", color=INK, ms=4)
decorate(a2, "", "Guided modes")
a2.set_yticks(range(1, n_guided.max() + 2)); a2.set_ylim(1, n_guided.max() + 0.6)
mark_regions(a2)
fig.text(0.01, 0.005, SUB + f"\nLast single-mode point {last_sm:.0f} nm, first multimode point {first_mm:.0f} nm; "
         "cutoff by linear extrapolation of TE$_1$ n$_{eff}$ to n$_{water}$", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(OUT / "fig4_single_mode_condition.png"); plt.close(fig)

# ---- Fig 5 (for 1.2): absorption loss ----------------------------------------
fig, ax = plt.subplots(figsize=(6.4, 4.2))
two_series(ax, loss_te, loss_tm)
ax.axhline(4.343 * 12.1, color=INK2, lw=1, ls=":")
ax.text(w.max(), 4.343 * 12.1 + 1.5, "bulk water 52.5 dB/cm", color=INK2, fontsize=8, ha="right")
decorate(ax, "Water-absorption propagation loss", "Loss (dB/cm)")
ax.set_ylim(0, None); mark_regions(ax)
fig.text(0.01, 0.005, SUB + "   |   from Im(n$_{eff}$)", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig(OUT / "fig5_loss_vs_width.png"); plt.close(fig)

# ---- clean data table ----------------------------------------------------------
with open(OUT / "width_sweep_clean.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["width_nm", "neff_TE0", "ng_TE0", "loss_TE0_dB_per_cm", "power_in_water_TE0_pct",
                 "neff_TM0", "ng_TM0", "loss_TM0_dB_per_cm", "power_in_water_TM0_pct", "guided_modes"])
    for i in range(len(w)):
        wr.writerow([int(w[i]), f"{neff_te[i]:.4f}", f"{ng_te[i]:.3f}", f"{loss_te[i]:.2f}", f"{fw_te[i]:.1f}",
                     f"{neff_tm[i]:.4f}", f"{ng_tm[i]:.3f}", f"{loss_tm[i]:.2f}", f"{fw_tm[i]:.1f}", n_guided[i]])

print(f"single-mode cutoff ~ {w_cut:.1f} nm (last 2-mode width {last_sm:.0f}, first 3-mode width {first_mm:.0f})")
print("saved to", OUT)
