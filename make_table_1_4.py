"""Deliverable 1.4 - summary table of the chosen waveguide, read from the raw result files."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 1.4"
OUT.mkdir(exist_ok=True)
LAM = 1.55e-6


def row_at(name, width):
    with open(HERE / name, newline="") as f:
        return next({k: float(v) for k, v in r.items()} for r in csv.DictReader(f)
                    if round(float(r["width_nm"])) == width)


sweep, sens = row_at("width_sweep.txt", 400), row_at("sensitivity_1_2.txt", 400)


def params(p):
    loss = sweep[f"loss_{p}_dBcm"]
    alpha = loss * 100 / (10 * np.log10(np.e))            # 1/m
    d = dict(neff=sweep[f"neff_{p}"], ng=sweep[f"ng_{p}"], S=sens[f"S_{p}"],
             fw=100 * sweep[f"fwater_{p}"], loss=loss, k=alpha * LAM / (4 * np.pi))
    d["shift"] = LAM * 1e9 * d["S"] / d["ng"]              # nm/RIU
    d["Qi"] = 2 * np.pi * d["ng"] / (LAM * alpha)
    return d


tm, te = params("TM"), params("TE")

# bend: log-linear crossing of the 10 % criterion from the TM0 points at 10 and 12 um
with open(HERE / "bend_1_2_run2.txt", newline="") as f:
    b = {float(r["radius_um"]): float(r["bend_loss_dBcm"]) for r in csv.DictReader(f) if r["pol"] == "TM"}
slope = np.log(b[10] / b[12]) / 2
r10 = 12 + np.log(b[12] / (0.1 * tm["loss"])) / slope
print(f"TM0 bend loss at 12 um = {100*b[12]/tm['loss']:.1f} % of absorption; 10 % at R = {r10:.2f} um; "
      f"trend at 15 um = {b[12]*np.exp(-3*slope):.2f} dB/cm")

rows = [
    ("Core width × thickness", "400 × 220 nm", "400 × 220 nm"),
    ("Polarization", "TE (TE$_0$)", "TM (TM$_0$)"),
    ("Effective index n$_{eff}$", f"{te['neff']:.4f}", f"{tm['neff']:.4f}"),
    ("Group index n$_g$", f"{te['ng']:.3f}", f"{tm['ng']:.3f}"),
    ("Sensitivity ∂n$_{eff}$/∂n$_{clad}$", f"{te['S']:.3f}", f"{tm['S']:.3f}"),
    ("Modal power in water", f"{te['fw']:.1f} %", f"{tm['fw']:.1f} %"),
    ("Water-absorption loss", f"{te['loss']:.1f} dB/cm", f"{tm['loss']:.1f} dB/cm"),
]
extra = [("Im(neff)", tm["k"], te["k"]), ("Resonance shift lambda*S/ng (nm/RIU)", tm["shift"], te["shift"]),
         ("Absorption-limited intrinsic Q", tm["Qi"], te["Qi"])]
for n, a, c in extra:
    print(f"{n}: TM {a:.5g}, TE {c:.5g}, ratio {a/c:.2f}")

plain = lambda s: s.replace("$", "").replace("_{", "_").replace("}", "").replace("_0", "0").replace("_g", "_g")
with open(OUT / "summary_table_1_4.csv", "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f)
    wr.writerow(["Parameter", "Chosen design (TE0)", "TM0, for comparison"])
    wr.writerows([[plain(c) for c in r] for r in rows])

INK, INK2 = "#191919", "#666666"
fig, ax = plt.subplots(figsize=(6.6, 3.5))
ax.axis("off")
ax.set_xlim(0, 1)
n = len(rows)
ax.set_ylim(-0.6, n + 1.0)
ax.axhspan(-0.0, n + 1.0, xmin=0.44, xmax=0.72, color="#e9f1fc", lw=0)
for x, t, ha in ((0.01, "Parameter", "left"), (0.58, "Chosen design", "center"), (0.86, "TM$_0$ (comparison)", "center")):
    ax.text(x, n + 0.5, t, ha=ha, va="center", fontsize=10, fontweight="bold", color=INK)
ax.plot([0, 1], [n, n], color=INK, lw=1.2)
for i, (a, v, c) in enumerate(rows):
    y = n - i - 0.5
    ax.text(0.01, y, a, va="center", fontsize=10, color=INK)
    ax.text(0.58, y, v, va="center", ha="center", fontsize=10, color=INK, fontweight="bold")
    ax.text(0.86, y, c, va="center", ha="center", fontsize=10, color=INK2)
    ax.plot([0, 1], [y - 0.5] * 2, color=INK if i == n - 1 else "#dddddd", lw=1.2 if i == n - 1 else 0.8)
ax.text(0.01, -0.35, "Suspended Si strip, pure water on all sides (n = 1.3154, 20 °C), λ = 1550 nm, FDE.",
        fontsize=8, color=INK2, va="center")
fig.tight_layout()
fig.savefig(OUT / "table_1_4_summary.png", dpi=300)
