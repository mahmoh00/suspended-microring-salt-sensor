"""Deliverable 2.3 - analytical through-port spectrum of the all-pass ring in pure water (TE0, w = 400 nm, R = 5 um)."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 2.3"
OUT.mkdir(exist_ok=True)

LAM0, NEFF, NG = 1550.0, 2.1766, 4.602          # nm, -, -
R_UM, LOSS = 5.0, 20.45                         # um, dB/cm
T_FDTD, GAP = 0.99239, 263                      # self-coupling from FDTD, gap in nm

SLOPE = (NEFF - NG) / LAM0                      # dneff/dlambda, 1/nm
L_nm = 2 * np.pi * R_UM * 1e3
a = 10 ** (-LOSS * L_nm * 1e-7 / 20)
alpha = LOSS * 100 / (10 * np.log10(np.e))      # power, 1/m

n_eff = lambda lam: NEFF + SLOPE * (lam - LAM0)


def T(lam, t):
    phi = 2 * np.pi * n_eff(lam) * L_nm / lam
    return (a * a - 2 * a * t * np.cos(phi) + t * t) / (1 - 2 * a * t * np.cos(phi) + (a * t) ** 2)


def resonance(m, L=L_nm):                       # m*lam = neff(lam)*L, linear in lam
    return (NEFF - SLOPE * LAM0) * L / (m - SLOPE * L)


print(f"L = {L_nm/1e3:.3f} um, a = {a:.5f}, 1-a^2 = {1-a*a:.5f}, 1-t^2 = {1-T_FDTD**2:.5f}, "
      f"alpha = {alpha:.1f} 1/m, slope = {SLOPE:.4e} 1/nm")
m0 = round(NEFF * L_nm / LAM0)
print(f"neff*L/lambda at 1550 = {NEFF*L_nm/LAM0:.4f}")
res = {m: resonance(m) for m in range(m0 - 2, m0 + 3)}
for m, l in res.items():
    print(f"  m = {m}: {l:.3f} nm")
lr = min(res.values(), key=lambda x: abs(x - LAM0))
mr = [m for m, l in res.items() if l == lr][0]
fsr = (res[mr - 1] - res[mr + 1]) / 2
Qi = 2 * np.pi * NG / (lr * 1e-9 * alpha)

table = []
for name, t in (("t = a (ideal critical coupling)", a), (f"t = {T_FDTD} (FDTD, gap {GAP} nm)", T_FDTD)):
    lam = np.linspace(lr - 0.4, lr + 0.4, 800001)
    y = T(lam, t)
    tmax = ((a + t) / (1 + a * t)) ** 2
    tmin = ((a - t) / (1 - a * t)) ** 2
    inside = lam[y <= (tmax + tmin) / 2]
    fwhm = inside[-1] - inside[0]
    er = 10 * np.log10(tmax / tmin) if tmin > 1e-12 else float("inf")
    theory = (1 - a * t) * lr ** 2 / (np.pi * NG * L_nm * np.sqrt(a * t))
    table.append((name, lr, fsr, fwhm, lr / fwhm, Qi, er, fsr / fwhm))
    print(f"{name}: FWHM {fwhm*1e3:.2f} pm (formula {theory*1e3:.2f}), QL {lr/fwhm:.0f}, Qi {Qi:.0f}, "
          f"ER {er:.1f} dB, finesse {fsr/fwhm:.0f}, T(1550) = {T(LAM0, t):.4f}")
print(f"resonances {res[mr+1]:.3f} / {lr:.3f} / {res[mr-1]:.3f}, FSR {lr-res[mr+1]:.2f} (blue side), "
      f"{res[mr-1]-lr:.2f} (red side), mean {fsr:.2f} nm")
print(f"radius for resonance at 1550 nm with m = {mr}: {mr*LAM0/NEFF/(2*np.pi)/1e3:.4f} um")

with open(OUT / "ring_performance.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["case", "resonance_nm", "FSR_nm", "FWHM_nm", "Q_loaded", "Q_intrinsic", "ER_dB", "finesse"])
    for r in table:
        wr.writerow([r[0], f"{r[1]:.3f}", f"{r[2]:.2f}", f"{r[3]:.4f}", f"{r[4]:.0f}", f"{r[5]:.0f}", f"{r[6]:.1f}", f"{r[7]:.0f}"])

INK, INK2, C1, C2 = "#191919", "#666666", "#257de0", "#f47230"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
FLOOR = -50
db = lambda y: np.maximum(10 * np.log10(np.maximum(y, 1e-12)), FLOOR - 10)
curves = ((a, C1, "-", 2.2, f"t = a = {a:.5f} (ideal)"),
          (T_FDTD, C2, "--", 1.8, f"t = {T_FDTD} (FDTD, gap {GAP} nm)"))

fig = plt.figure(figsize=(7.4, 6.8))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.05])
top, zl, zd = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
wide = np.sort(np.concatenate([np.linspace(1530, 1570, 40001)] +
                              [l + np.linspace(-0.3, 0.3, 6001) for l in res.values() if 1530 < l < 1570]))
near = np.linspace(-0.25, 0.25, 20001)
for t, c, ls, lw, lab in curves:
    top.plot(wide, T(wide, t), ls, color=c, lw=lw, label=lab)
    zl.plot(near, T(lr + near, t), ls, color=c, lw=lw)
    zd.plot(near, db(T(lr + near, t)), ls, color=c, lw=lw)
top.axvline(LAM0, color=INK2, lw=1, ls=":")
top.text(LAM0 - 0.4, 0.5, "laser\n1550 nm", ha="right", va="center", fontsize=8.5, color=INK2)
for l in res.values():
    if 1530 < l < 1570:
        top.text(l - 0.5, 0.06, f"{l:.2f} nm", fontsize=9, color=INK, ha="right", bbox=dict(fc="white", ec="none", pad=1))
top.set(xlim=(1530, 1570), ylim=(0, 1.05), xlabel="Wavelength (nm)", ylabel="Transmission T")
fig.suptitle("Through-port spectrum in pure water: TE$_0$, w = 400 nm, R = 5 µm", x=0.012, ha="left",
             fontweight="bold", fontsize=11, color=INK)
fig.legend(*top.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.005, 0.962), ncol=2, fontsize=9)
fw = table[1][3]
half = (((a + T_FDTD) / (1 + a * T_FDTD)) ** 2 + ((a - T_FDTD) / (1 - a * T_FDTD)) ** 2) / 2
zl.annotate("", (-fw / 2, half), xytext=(fw / 2, half), arrowprops=dict(arrowstyle="<->", color=INK, lw=1, shrinkA=0, shrinkB=0))
zl.text(fw / 2 + 0.015, half - 0.02, f"FWHM\n{fw*1e3:.0f} pm", fontsize=9, color=INK, va="center")
zl.set(xlim=(-0.25, 0.25), ylim=(0, 1.05), xlabel=f"λ − {lr:.2f} nm (nm)", ylabel="Transmission T")
zl.set_title("Zoom, linear scale", loc="left", fontsize=10, color=INK)
zd.set(xlim=(-0.25, 0.25), ylim=(FLOOR, 2), xlabel=f"λ − {lr:.2f} nm (nm)", ylabel="Transmission (dB)")
zd.set_title("Zoom, dB scale", loc="left", fontsize=10, color=INK)
zd.text(0.02, -44, f"ideal: T → 0\nFDTD t: {table[1][6]:.0f} dB", fontsize=9, color=INK, va="center")
fig.text(0.012, 0.008, f"Analytical all-pass model, a = {a:.5f} (loss {LOSS} dB/cm), n$_{{eff}}$ = {NEFF}, n$_g$ = {NG} at 1550 nm.\n"
         "Loss and t taken as constant with wavelength.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.045, 1, 0.94))
fig.savefig(OUT / "fig13_ring_spectrum.png", dpi=300)
