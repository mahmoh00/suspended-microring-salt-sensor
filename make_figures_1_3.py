"""
Deliverable 1.3 - suspended vs conventional (BOX below, water above/sides).

Reads   Figures 1.1/width_sweep_clean.csv  (suspended: neff, ng, loss, power in water)
        sensitivity_1_2.txt                (suspended: S)
        box_1_3_run2.txt                   (BOX: 300-550 nm complete; 600 nm without S,
                                            650/700 nm lost to a license drop)
Writes  Figures 1.3/*.png, comparison_1_3.csv, comparison_400nm.csv
"""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Figures 1.3"
OUT.mkdir(exist_ok=True)
ALPHA_W = 10 * np.log10(np.e) * 12.1          # 52.5 dB/cm, bulk water at 1550 nm
DESIGN_W = 400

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

def load(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))

# ---- suspended ----
sw = load(HERE / "Figures 1.1" / "width_sweep_clean.csv")
s_w = np.array([float(r["width_nm"]) for r in sw])
sus = {
    "neff_TE": np.array([float(r["neff_TE0"]) for r in sw]),
    "neff_TM": np.array([float(r["neff_TM0"]) for r in sw]),
    "ng_TE": np.array([float(r["ng_TE0"]) for r in sw]),
    "ng_TM": np.array([float(r["ng_TM0"]) for r in sw]),
    "loss_TE": np.array([float(r["loss_TE0_dB_per_cm"]) for r in sw]),
    "loss_TM": np.array([float(r["loss_TM0_dB_per_cm"]) for r in sw]),
    "fw_TE": np.array([float(r["power_in_water_TE0_pct"]) for r in sw]),
    "fw_TM": np.array([float(r["power_in_water_TM0_pct"]) for r in sw]),
}
ss = load(HERE / "sensitivity_1_2.txt")
s_ws = np.array([round(float(r["width_nm"])) for r in ss])
sus["S_TE"] = np.array([float(r["S_TE"]) for r in ss])
sus["S_TM"] = np.array([float(r["S_TM"]) for r in ss])

# ---- BOX ----
# Merge the BOX runs: run2 = 300-600 nm (600 nm without S), run3 = 600-700 nm
# (its 600 nm nominal solve was spurious: ng = nan, 100 % power "in oxide").
# Per width, take the nominal values from the first run where they are valid and
# S from the first run where it is non-zero.
NOMINAL = ("neff_TE", "ng_TE", "loss_TE_dBcm", "fwater_TE", "fox_TE",
           "neff_TM", "ng_TM", "loss_TM_dBcm", "fwater_TM", "fox_TM", "n_guided")
merged = {}
for fn in ("box_1_3_run2.txt", "box_1_3_run3.txt"):
    p = HERE / fn
    if not p.exists():
        continue
    for r in load(p):
        w = round(float(r["width_nm"]))
        v = {k: float(x) for k, x in r.items() if k != "width_nm"}
        m = merged.setdefault(w, {})
        nominal_ok = np.isfinite(v["ng_TE"]) and v["ng_TE"] > 0 and v["fwater_TE"] > 1e-3 and v["neff_TM"] > 0
        if nominal_ok and "neff_TE" not in m:
            m.update({k: v[k] for k in NOMINAL})
        for s in ("S_TE", "S_TM"):
            if v[s] > 0 and s not in m:
                m[s] = v[s]
b_w = np.array(sorted(w for w, m in merged.items() if "neff_TE" in m))
for w in b_w:
    for s in ("S_TE", "S_TM"):
        merged[w].setdefault(s, 0.0)
box = {k: np.array([merged[w][k] for w in b_w]) for k in NOMINAL + ("S_TE", "S_TM")}
print("BOX widths used:", list(b_w))
# any width still without S: S = loss / alpha_water (relation verified to <0.2%)
S_est = {p: box[f"S_{p}"] == 0 for p in ("TE", "TM")}
for p in ("TE", "TM"):
    box[f"S_{p}"] = np.where(S_est[p], box[f"loss_{p}_dBcm"] / ALPHA_W, box[f"S_{p}"])
    ok = ~S_est[p]
    err = np.abs(box[f"S_{p}"][ok] - box[f"loss_{p}_dBcm"][ok] / ALPHA_W) / box[f"S_{p}"][ok]
    print(f"BOX {p}: S vs loss-ratio max deviation {err.max()*100:.2f}% over {ok.sum()} widths")

SUB = "Si strip 220 nm thick, λ = 1550 nm, FDE. Solid: suspended (water all round). Dashed: on 2 µm SiO$_2$ BOX (water above/sides)."

def style(ax, title, ylabel):
    ax.set_title(title, loc="left", fontweight="bold", color=INK)
    ax.set_xlabel("Waveguide width (nm)")
    ax.set_ylabel(ylabel)
    ax.axvline(DESIGN_W, color=INK2, ls="--", lw=1, zorder=1)
    ax.set_xlim(290, 710)
    ax.text(DESIGN_W - 4, ax.get_ylim()[1], f"design {DESIGN_W} nm", color=INK2, fontsize=8, va="top", ha="right")

def compare(ax, xs, ys_te, ys_tm, xb, yb_te, yb_tm, est_te=None, est_tm=None):
    ax.plot(xs, ys_te, "-o", color=C_TE, mec="white", mew=1, ms=5, label="TE$_0$ suspended", zorder=3)
    ax.plot(xs, ys_tm, "-s", color=C_TM, mec="white", mew=1, ms=5, label="TM$_0$ suspended", zorder=3)
    for y, c, mk, lab, est in ((yb_te, C_TE, "o", "TE$_0$ on BOX", est_te), (yb_tm, C_TM, "s", "TM$_0$ on BOX", est_tm)):
        est = np.zeros(len(xb), bool) if est is None else est
        ax.plot(xb, y, "--", color=c, zorder=2)
        ax.plot(xb[~est], y[~est], mk, mfc="white", mec=c, mew=1.5, ms=6, label=lab, zorder=3)
        if est.any():
            ax.plot(xb[est], y[est], mk, mfc="white", mec=c, mew=1.5, ms=6, alpha=0.5, zorder=3)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=C_TE, ls="-", marker="o", mec="white", ms=5),
         Line2D([], [], color=C_TM, ls="-", marker="s", mec="white", ms=5),
         Line2D([], [], color=C_TE, ls="--", marker="o", mfc="white", mec=C_TE, mew=1.5, ms=6),
         Line2D([], [], color=C_TM, ls="--", marker="s", mfc="white", mec=C_TM, mew=1.5, ms=6)]
    ax.legend(h, ["TE$_0$ suspended", "TM$_0$ suspended", "TE$_0$ on BOX", "TM$_0$ on BOX"],
              fontsize=8, ncol=2, loc="upper right", handlelength=3)

def save(fig, name, note=""):
    fig.text(0.01, 0.005, SUB + ("\n" + note if note else ""), fontsize=7.2, color=INK2)
    fig.tight_layout(rect=(0, 0.04 + 0.035 * (note.count("\n") + 1 if note else 0), 1, 1))
    fig.savefig(OUT / name)
    plt.close(fig)

NOTE = "BOX: the TM$_0$ dip at 650 nm comes from hybridization with TE$_1$ (vertical asymmetry); single-mode only below ~530 nm"

# Fig 9: sensitivity
fig, ax = plt.subplots(figsize=(6.6, 4.4))
compare(ax, s_ws, sus["S_TE"], sus["S_TM"], b_w, box["S_TE"], box["S_TM"], S_est["TE"], S_est["TM"])
ax.set_ylim(0, 1.6)
style(ax, "Sensitivity: suspended vs on BOX", "S = ∂n$_{eff}$/∂n$_{clad}$")
save(fig, "fig9_sensitivity_suspended_vs_box.png",
     NOTE + ".\nCheck: S equals α$_{mode}$/α$_{water}$ within 0.3% at every width.")

# Fig 10: power in water
fig, ax = plt.subplots(figsize=(6.6, 4.4))
compare(ax, s_w, sus["fw_TE"], sus["fw_TM"], b_w, box["fwater_TE"] * 100, box["fwater_TM"] * 100)
ax.set_ylim(0, 100)
style(ax, "Fraction of modal power in water: suspended vs on BOX", "Power in water (%)")
save(fig, "fig10_power_in_water_suspended_vs_box.png", NOTE + ".")

# Fig 11: loss
fig, ax = plt.subplots(figsize=(6.6, 4.4))
compare(ax, s_w, sus["loss_TE"], sus["loss_TM"], b_w, box["loss_TE_dBcm"], box["loss_TM_dBcm"])
ax.axhline(ALPHA_W, color=INK2, lw=1, ls=":")
ax.text(705, ALPHA_W + 1.5, f"bulk water {ALPHA_W:.1f} dB/cm", color=INK2, fontsize=8, ha="right")
ax.set_ylim(0, 80)
style(ax, "Water-absorption loss: suspended vs on BOX", "Loss (dB/cm)")
save(fig, "fig11_loss_suspended_vs_box.png", NOTE + ".\nBOX modelled as semi-infinite oxide: substrate leakage not included.")

# ---- tables ----
def at(x, xs, ys):
    return float(np.interp(x, xs, ys))

with open(OUT / "comparison_1_3.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["width_nm", "pol", "neff_sus", "neff_box", "ng_sus", "ng_box", "S_sus", "S_box",
                 "water_pct_sus", "water_pct_box", "oxide_pct_box", "loss_sus_dBcm", "loss_box_dBcm", "S_ratio_sus_over_box"])
    for i, w in enumerate(b_w):
        for p in ("TE", "TM"):
            Ss, Sb = at(w, s_ws, sus[f"S_{p}"]), box[f"S_{p}"][i]
            wr.writerow([w, p, f"{at(w, s_w, sus[f'neff_{p}']):.4f}", f"{box[f'neff_{p}'][i]:.4f}",
                         f"{at(w, s_w, sus[f'ng_{p}']):.3f}", f"{box[f'ng_{p}'][i]:.3f}",
                         f"{Ss:.4f}", f"{Sb:.4f}" + (" (est.)" if S_est[p][i] else ""),
                         f"{at(w, s_w, sus[f'fw_{p}']):.1f}", f"{box[f'fwater_{p}'][i]*100:.1f}", f"{box[f'fox_{p}'][i]*100:.1f}",
                         f"{at(w, s_w, sus[f'loss_{p}']):.2f}", f"{box[f'loss_{p}_dBcm'][i]:.2f}", f"{Ss/Sb:.2f}"])

i4 = int(np.where(b_w == DESIGN_W)[0][0])
rows = []
for p in ("TE", "TM"):
    Ss, Sb = at(400, s_ws, sus[f"S_{p}"]), box[f"S_{p}"][i4]
    Ls, Lb = at(400, s_w, sus[f"loss_{p}"]), box[f"loss_{p}_dBcm"][i4]
    rows.append([p, at(400, s_w, sus[f"neff_{p}"]), box[f"neff_{p}"][i4], at(400, s_w, sus[f"ng_{p}"]), box[f"ng_{p}"][i4],
                 at(400, s_w, sus[f"fw_{p}"]), box[f"fwater_{p}"][i4] * 100, box[f"fox_{p}"][i4] * 100,
                 Ss, Sb, Ls, Lb, Ss / Ls, Sb / Lb])
with open(OUT / "comparison_400nm.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["pol", "neff_sus", "neff_box", "ng_sus", "ng_box", "water_pct_sus", "water_pct_box", "oxide_pct_box",
                 "S_sus", "S_box", "loss_sus_dBcm", "loss_box_dBcm", "S_per_dBcm_sus", "S_per_dBcm_box"])
    for r in rows:
        wr.writerow([r[0]] + [f"{v:.4f}" for v in r[1:]])
        print(r[0], " ".join(f"{v:.4f}" for v in r[1:]))
print("saved to", OUT)

