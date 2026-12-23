"""Deliverable 2.1 - coupler kappa^2 and t vs gap (TE0, w = 400 nm, R = 5 um, water, FDTD at 1548.39 nm).
Interpolation: straight lines in ln(kappa^2) and ln(1 - t^2) between the simulated gaps (no extrapolation)."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 2.1"
OUT.mkdir(exist_ok=True)

gap = np.array([150.0, 200.0, 250.0, 300.0])                 # nm
k2 = np.array([0.083619, 0.0386, 0.0179, 0.0083])
t2 = np.array([0.916255, 0.9613, 0.9820, 0.9915])

k2_at = lambda g: np.exp(np.interp(g, gap, np.log(k2)))
t_at = lambda g: np.sqrt(1 - np.exp(np.interp(g, gap, np.log(1 - t2))))

# single-exponential fit, for the trend and its quality
slope, icpt = np.polyfit(gap, np.log(k2), 1)
err = np.abs(np.exp(icpt + slope * gap) / k2 - 1).max()

# round-trip amplitude of the R = 5 um TE0 ring from the bend simulation
with open(HERE / "bend_1_2_run2.txt", newline="") as f:
    loss = next(float(r["loss_total_dBcm"]) for r in csv.DictReader(f)
                if r["pol"] == "TE" and float(r["radius_um"]) == 5)
L_cm = 2 * np.pi * 5e-4


def critical(loss_db_cm):
    a = 10 ** (-loss_db_cm * L_cm / 20)
    g = np.linspace(150, 300, 150001)
    return a, g[np.argmin(np.abs(t_at(g) - a))]


a, gc = critical(loss)
print(f"fit: kappa^2 = {np.exp(icpt):.4f} exp({slope:.5f} g), decay length {-1/slope:.1f} nm, max error {100*err:.2f} %")
print(f"loss {loss:.3f} dB/cm, a = {a:.5f}, 1-a^2 = {1-a*a:.5f}; critical gap {gc:.1f} nm, "
      f"kappa^2 there {k2_at(gc):.5f}, t {t_at(gc):.5f}")
g_k = gap[2] + 50 * np.log(k2[2] / (1 - a * a)) / np.log(k2[2] / k2[3])
print(f"critical gap from kappa^2 = 1-a^2 instead: {g_k:.1f} nm")
for extra in (1, 3, 5):
    ae, ge = critical(loss + extra)
    print(f"  +{extra} dB/cm extra loss: a = {ae:.5f}, gap = {ge:.1f} nm")

with open(OUT / "coupler_interpolated.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["gap_nm", "kappa2", "t", "source"])
    for g in range(150, 301, 10):
        wr.writerow([g, f"{k2_at(g):.5f}", f"{t_at(g):.5f}", "FDTD" if g in gap else "interpolated"])

INK, INK2, C = "#191919", "#666666", "#257de0"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
g = np.linspace(150, 300, 400)
fig, axes = plt.subplots(2, 1, figsize=(6.4, 6.4), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
for ax, y, pts, yc in ((axes[0], k2_at(g), k2, k2_at(gc)), (axes[1], t_at(g), np.sqrt(t2), t_at(gc))):
    ax.plot(g, y, "-", color=C, lw=2, label="Interpolated")
    ax.plot(gap, pts, "o", color=C, ms=8, mec="white", mew=1.2, zorder=3, label="FDTD simulation")
    ax.axvline(gc, color=INK2, lw=1, ls="--", zorder=1)
    ax.plot([gc], [yc], "D", color=INK, ms=7, mec="white", mew=1, zorder=4, label="Critical coupling (t = a)")
ax = axes[0]
ax.set_yscale("log")
ax.set_ylim(0.006, 0.12)
ticks = [0.01, 0.02, 0.05, 0.1]
ax.set_yticks(ticks, [str(v) for v in ticks])
ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.set_ylabel("Power coupling κ² (log scale)")
ax.set_title("Coupler response vs gap: TE$_0$, w = 400 nm, R = 5 µm", loc="left", fontweight="bold", color=INK, fontsize=11)
ax.annotate(f"gap ≈ {gc:.0f} nm\nκ² ≈ {k2_at(gc):.4f}", (gc, k2_at(gc)), xytext=(10, 14), textcoords="offset points",
            fontsize=9, color=INK)
ax.legend(loc="lower left", fontsize=9)
axes[1].set_ylabel("Through coupling t")
axes[1].set_xlabel("Bus–ring gap (nm)")
axes[1].set_xlim(143, 307)
axes[1].annotate(f"t = a ≈ {a:.4f}", (gc, a), xytext=(8, -16), textcoords="offset points", fontsize=9, color=INK)
fig.text(0.01, 0.008, "FDTD in water at 1548.39 nm. Interpolated linearly in ln κ² and ln(1 − t²).\n"
         f"a is the round-trip amplitude for {loss:.1f} dB/cm (water absorption + bend loss at R = 5 µm).",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "fig12_coupling_vs_gap.png", dpi=300)
