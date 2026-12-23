# Suspended Silicon Microring Salt Sensor

ECE 445 Photonics Microsystems, Ain Shams University, 2026/2027

## Overview
This project designs a sensor for salt (NaCl) concentration in water using a suspended silicon microring resonator. A change in concentration changes the water's refractive index, which shifts the ring's resonance. With a fixed 1550 nm laser, the shift appears as a change in transmitted intensity. Removing the buried oxide (BOX) lets water surround the waveguide on all sides.

**Status:** waveguide design and ring design in pure water are done. Salt sensing response and fabrication process flow are still to come.

## 1. Waveguide mode analysis

### Effective index vs width
![Effective index vs width](Figures%201.1/fig1_neff_vs_width.png)

The effective index rises with width as the mode is confined more in silicon. TE0 stays well above TM0, so it is more strongly confined.

### Group index vs width
![Group index vs width](Figures%201.1/fig2_ng_vs_width.png)

The group index sets the ring's free spectral range. At the 400 nm design width it is 4.602 for TE0.

### Power in water
![Power in water](Figures%201.1/fig3_power_in_water.png)

Narrower waveguides push more light into the water. At 400 nm, TE0 has 24.0% of its power in water and TM0 has 67.3%.

### Single-mode condition
![Single-mode condition](Figures%201.1/fig4_single_mode_condition.png)

The first higher-order mode appears at about 430 nm (extrapolated). At 400 nm only the fundamental TE0 and TM0 modes are guided.

### Absorption loss vs width
![Absorption loss vs width](Figures%201.1/fig5_loss_vs_width.png)

Water absorbs light at 1550 nm, so more overlap with water means more loss. TE0 loses 20.3 dB/cm at 400 nm, against 64.8 dB/cm for TM0.

## 2. Sensitivity and loss

### Sensitivity vs width
![Sensitivity vs width](Figures%201.2/fig6_sensitivity_vs_width.png)

Sensitivity is the change in effective index per change in water index. It is 0.387 for TE0 and 1.235 for TM0 at 400 nm. The open markers are an independent check using the absorption ratio.

### Water absorption loss
![Water absorption loss](Figures%201.2/fig7_loss_vs_width.png)

The same loss trend as above, plotted for the sensitivity study. The dotted line is the loss of bulk water (52.5 dB/cm).

### Bend loss vs radius
![Bend loss vs radius](Figures%201.2/fig8_bend_loss_vs_radius.png)

At 5 µm, TE0 bend loss is only 0.14 dB/cm, small compared with water absorption. TM0 needs a radius above 12 µm. Open markers are lower bounds.

## 3. Suspended vs on buried oxide

### Sensitivity comparison
![Sensitivity comparison](Figures%201.3/fig9_sensitivity_suspended_vs_box.png)

Suspending the waveguide raises TE0 sensitivity at 400 nm from 0.276 to 0.387, about 1.4 times.

### Power in water comparison
![Power in water comparison](Figures%201.3/fig10_power_in_water_suspended_vs_box.png)

For TE0 at 400 nm, the power in water rises from 12.7% to 24.0% after suspension.

### Loss comparison
![Loss comparison](Figures%201.3/fig11_loss_suspended_vs_box.png)

TE0 loss also rises, from 14.5 to 20.3 dB/cm. The gain in sensitivity therefore comes with a similar increase in water loss. Substrate leakage is not included.

## 4. Chosen waveguide

### Summary table
![Summary table](Figures%201.4/table_1_4_summary.png)

TE0 was chosen for its lower loss and ability to work in a compact 5 µm ring.

## 5. Ring resonator in pure water

### Coupling vs gap
![Coupling vs gap](Figures%202.1/fig12_coupling_vs_gap.png)

A wider gap couples less power from the bus into the ring. Circles are FDTD simulations and the line is interpolated. Critical coupling is at about 263 nm, a value read from the interpolation.

### Ring transmission spectrum
![Ring transmission spectrum](Figures%202.3/fig13_ring_spectrum.png)

Analytical through-port response of the 5 µm ring. The resonance is at 1551.93 nm, with a free spectral range of 16.66 nm, a linewidth of 80 pm, a loaded Q of about 19,500 and an extinction ratio of about 36 dB.

## Tools
Ansys Lumerical (MODE, FDTD, INTERCONNECT) and Python (NumPy, Matplotlib).

## Repository contents
- `Figures 1.1` to `Figures 2.3`: plots and result tables
- `*.lsf`: Lumerical scripts
- `*.py`: plotting scripts
- `*.txt`: raw sweep results
- `*.lms`, `*.fsp`, `*.icp`: simulation files
- `Presentation` and `.pptx`: slides
