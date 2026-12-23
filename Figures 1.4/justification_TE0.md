# Deliverable 1: justification text (chosen design: TE0, 400 nm)

## 1.1 Choice of width and polarization

A width of 400 nm and the fundamental TE mode (TE0) were chosen.

**Width.** The first higher-order mode appears between 420 nm and 440 nm; extrapolating its effective index to that of water gives a cutoff of about 430 nm. At 400 nm the waveguide therefore supports only the fundamental TE and TM modes, with a margin of about 30 nm for fabrication error. A narrower core would place more power in the water, but the absorption loss would rise steeply (from 20.3 dB/cm at 400 nm to 49.1 dB/cm at 300 nm).

**Polarization.** TM0 has more power in the water than TE0 (67.3% against 24.0%), but also a higher loss (64.8 dB/cm against 20.3 dB/cm). TE0 was chosen because it is more strongly confined, which gives a lower loss and allows a compact ring, as shown in Section 1.2. Because the waveguide also guides TM0, the input light must be launched in the TE polarization.

## 1.2 Sensitivity, loss and bend radius

At 400 nm the sensitivity is 0.387 for TE0 and 1.235 for TM0. However, the ratio of sensitivity to absorption loss is the same for both modes (0.0191 per dB/cm). In a critically coupled ring limited by water absorption, the larger resonance shift of TM0 is therefore offset by its broader resonance, and TM0 offers little net benefit.

The bend loss separates the two modes. At a radius of 5 µm, the bend loss of TE0 is 0.14 dB/cm, less than 1% of its absorption loss. For TM0 no confined mode was found at radii of 8 µm or less, and its bend loss falls below 10% of its absorption loss only just above 12 µm. TE0 therefore allows a 5 µm ring, with a smaller footprint and a larger free spectral range.

The minimum usable radius was defined as the radius at which the bend loss is 10% of the absorption loss. TE0 meets this criterion at every simulated radius, down to 3 µm (0.40 dB/cm, or 2%). Smaller radii could not be simulated with the window used.

## 1.3 Is suspending the waveguide worth it?

For TE0 at 400 nm, suspending the waveguide raises the sensitivity from 0.276 to 0.387 (a factor of 1.4) and the power in the water from 12.7% to 24.0%. The absorption loss rises by the same factor, from 14.5 dB/cm to 20.3 dB/cm, so the ratio of sensitivity to absorption loss does not change.

The benefit for TE0 is therefore a 1.4 times larger resonance shift, not a proportionally lower detection limit. Suspension also makes the waveguide less affected by losses that do not come from the water, such as sidewall scattering, because these become a smaller part of the total loss. For example, an assumed extra loss of 3 dB/cm in both waveguides would leave the suspended one about 5% better in sensitivity per unit loss. These gains are modest and must be weighed against the release etch, the risk of stiction and the mechanical fragility of the structure. The gain is larger for TM0 (a factor of 2.4), but TM0 is not suitable for a 5 µm ring.

The BOX was modelled as semi-infinite, so leakage into the silicon substrate is not included.

## 1.4 Summary

The chosen waveguide is a 400 nm x 220 nm suspended silicon strip operated in TE0, with n_eff = 2.1766, n_g = 4.602, a sensitivity of 0.387, 24.0% of the modal power in the water and a water-absorption loss of 20.3 dB/cm.
