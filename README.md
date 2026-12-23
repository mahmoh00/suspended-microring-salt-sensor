# Suspended Silicon Microring Salt Sensor

ECE 445 Photonics Microsystems, Ain Shams University, 2026/2027

## Overview
This project designs a sensor that measures salt (NaCl) concentration in water using a silicon microring resonator. A change in concentration changes the water's refractive index, which shifts the ring's resonance. With a fixed 1550 nm laser, that shift appears as a change in transmitted intensity.

The buried oxide under the waveguide is removed, so water surrounds the silicon core on all sides and interacts more with the guided light.

## Waveguide design

| Parameter | Value |
|---|---|
| Cross-section | 400 × 220 nm |
| Mode | TE0 |
| Effective index | 2.1766 |
| Group index | 4.602 |
| Sensitivity (∂neff/∂nclad) | 0.387 |
| Modal power in water | 24.0 % |
| Water absorption loss | 20.3 dB/cm |

TM0 is more sensitive (1.235), but its water absorption loss is about three times higher (64.8 dB/cm).

![Effective index vs width](Figures%201.1/fig1_neff_vs_width.png)

## Ring resonator in pure water

| Parameter | Value |
|---|---|
| Radius | 5 µm |
| Coupling gap (near critical coupling) | 263 nm |
| Resonance wavelength | 1551.93 nm |
| Free spectral range | 16.66 nm |
| Linewidth (FWHM) | 0.080 nm |
| Loaded Q | about 19,500 |
| Intrinsic Q | about 39,600 |
| Extinction ratio | 35.8 dB |

Ring values are from the analytical model, using simulated waveguide and coupler data.

![Ring spectrum](Figures%202.3/fig13_ring_spectrum.png)

## Tools
Ansys Lumerical (MODE, FDTD, INTERCONNECT) and Python (NumPy, Matplotlib).

## Repository contents
- `Figures 1.1` to `Figures 2.3`: plots and result tables
- `*.lsf`: Lumerical scripts
- `*.py`: plotting scripts
- `*.txt`: raw sweep results
- `*.lms`, `*.fsp`, `*.icp`: simulation files
- `Presentation` and `.pptx`: slides

## Remaining work
- Salt concentration sensing response
- Fabrication process flow
