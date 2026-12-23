"""Builds the project slides (one HTML file per slide) from the result files, plus a local preview page."""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
P = HERE / "deck" / "project"
(P / "slides").mkdir(parents=True, exist_ok=True)

# look of the faculty template (Deliverable2_Ring_Resonator.pptx)
BLUE, INK, BODY, BG, PANEL = "#0B5F9F", "#141414", "#5D5D5E", "#FFFFFF", "#EAF2F9"
BG_COVER, BG_PAGE = "/_blob/99785d4cda5b37e3737c2238d0794c78", "/_blob/ee010e9d3407b67c278de4b1035887bd"      # uploaded figures/bg_cover.png and figures/bg_page.png


def rows(path):
    with open(DATA / path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def col(rs, k):
    return [float(r[k]) for r in rs]


# ---------------------------------------------------------------- figures made by the make_figure*.py scripts
FIGS = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))      # name: [url, local file, width px, height px]


def fig(name, x, y, h, alt):
    """white card holding one figure, h = picture height; returns (html, card width)"""
    url, _, W0, H0 = FIGS[name]
    w = round(h * W0 / H0)
    return (f'<div class="fig" style="left:{x}px;top:{y}px;width:{w+32}px;height:{h+32}px">'
            f'<img src="{url}" alt="{alt}" style="width:{w}px;height:{h}px;object-fit:contain"></div>'), w + 32


def figslide(sid, title, sub, name, alt, points, notes, h=612):
    im, w = fig(name, 128, 270, h, alt)
    x = 128 + w + 32
    slide(sid, title, sub, im + side(x, 282, 1792 - x, points), notes)


# ---------------------------------------------------------------- slide helper
order, titles = [], {}


def style_tables(html):
    """blue header, blue first column and light-blue bands, as in the template"""
    def one(m):
        out, trs = m.group(1).replace("<table ", "<table data-cells "), re.findall(r"<tr[^>]*>.*?</tr>", m.group(2), re.S)
        for i, r in enumerate(trs):
            if i == 0:
                r = re.sub(r'<th(?: style="([^"]*)")?>', lambda k: f'<th style="{(k.group(1) + ";") if k.group(1) else ""}background:{BLUE};color:#FFFFFF">', r)
            else:
                r = r.replace("<td>", f'<td style="color:{BLUE};font-weight:700">', 1)
                if i % 2 == 0:
                    r = r.replace("<tr>", f'<tr style="background:{PANEL}">')
            out += r + "\n"
        return out + "</table>"
    return re.sub(r"(<table [^>]*>)(.*?)</table>", one, html, flags=re.S)


def trans(sid):
    """slide transition when presenting: a push at the end of each part, a fade everywhere else"""
    if sid == "lossformulas":
        return ""
    k, ms = ("push", 600) if sid in ("fdesetup", "summary", "ringsummary") else ("fade", 400)
    return f' data-transition="{k}" data-transition-style="{ms}ms"'


def slide(sid, title, sub, body, notes, src="", cls="page"):
    body = style_tables(body)
    order.append(sid)
    titles[sid] = title
    foot = (f'<p class="foot" style="left:128px;width:1500px">{src}</p>' if src else "") + '<p class="foot num"></p>'
    head = f"<h2>{title}</h2>\n" + (f'<p class="sub">{sub}</p>\n' if sub else "")
    html = f'<section id="{sid}" class="{cls}"{trans(sid)}>\n<img class="bg" src="{BG_PAGE}" alt="" data-alt="decorative">\n{head}{body}\n{foot}\n<aside>{notes}</aside>\n</section>\n'
    (P / "slides" / f"{sid}.html").write_text(html, encoding="utf-8")


def side(x, y, w, items):
    """stack of short points: (heading, text)"""
    return (f'<div class="side" style="left:{x}px;top:{y}px;width:{w}px">' +
            "".join(f'<div class="pt"><h3>{a}</h3><p>{b}</p></div>' for a, b in items) + "</div>")


NE, NG_, TE0, TM0 = "n<sub>eff</sub>", "n<sub>g</sub>", "TE<sub>0</sub>", "TM<sub>0</sub>"
FDE = "Lumerical MODE (FDE), 1550 nm, 220 nm thick Si, water on all sides"

# ---------------------------------------------------------------- 1 cover
order.append("cover")
(P / "slides" / "cover.html").write_text(f'''<section id="cover" class="page"{trans("cover")}>
<img class="bg" src="{BG_COVER}" alt="Faculty of Engineering, Ain Shams University logo over a line drawing of a dome">
<h1>Suspended silicon microring<br>for measuring salt in water</h1>
<p class="lead">Phase 1, waveguide design, and Phase 2, ring design in pure water</p>
<p class="course">ECE 445 Photonics Microsystems, major task</p>
<p class="names">Mahmoud Mohamed, Mostafa Mahmoud, Youssef Khaled<br>Faculty of Engineering, Ain Shams University</p>
<aside>Introduce the team and what each member did. We cover the waveguide design and the ring design in pure water. The salt response and the fabrication flow come next.</aside>
</section>
''', encoding="utf-8")

# ---------------------------------------------------------------- 2 principle
steps = [("Salt concentration", "0 to 5 wt% NaCl dissolved in the water"),
         ("Water index n", "The index around the silicon core changes"),
         (f"Mode index {NE}", "The part of the mode in the water feels the change"),
         ("Resonance", "The ring’s dip moves to another wavelength"),
         ("Power at 1550&nbsp;nm", "A fixed laser and a detector read the change")]
cards = "".join(f'<div class="step"><p class="n">{i+1}</p><h3>{a}</h3><p class="t">{b}</p></div>' for i, (a, b) in enumerate(steps))
slide("principle", "How the sensor works", "Salt changes the water’s index, and the ring turns that into a change in transmitted power.",
      f'<div class="steps">{cards}</div>'
      '<p class="big" style="position:absolute;left:128px;top:730px;width:1640px">The core is suspended, with the oxide under it removed, so water surrounds it on all four sides and more of the light passes through the water.</p>',
      "Walk through the chain from left to right. The measured quantity is the transmitted intensity at 1550 nm, not the wavelength itself.")

# ---------------------------------------------------------------- 3 model
xs = '''<div style="position:absolute;left:128px;top:300px;width:780px;height:600px;background:#EAF2F9;border-radius:12px">
<p class="lb" style="left:32px;top:26px;width:400px;text-align:left;color:#141414;font-weight:600">Water, all four sides</p>
<div style="position:absolute;left:190px;top:200px;width:400px;height:220px;box-sizing:border-box;background:#0B5F9F;padding:88px 0 0"><p style="font-size:32px;color:#FFFFFF;text-align:center">Silicon core</p></div>
<p class="lb" style="left:190px;top:440px;width:400px;color:#141414">width, swept 300 to 700 nm</p>
<p class="lb" style="left:610px;top:294px;width:150px;text-align:left;color:#141414">220 nm</p>
</div>'''
slide("model", "Simulation model and water data", "One cross-section, solved with the FDE mode solver at 1550 nm.",
      xs + '''<div style="position:absolute;left:990px;top:300px;width:802px"><table class="tb"><tr><th style="width:56%">Input</th><th>Value</th></tr>
<tr><td>Water index n (20 °C)</td><td>1.3154</td></tr><tr><td>Water extinction k</td><td>1.49 × 10<sup>−4</sup></td></tr>
<tr><td>Water absorption</td><td>12.1 cm<sup>−1</sup> (52.5 dB/cm)</td></tr><tr><td>Silicon and oxide</td><td>Palik (Lumerical)</td></tr>
<tr><td>Boundaries</td><td>PML, all four sides</td></tr></table></div>''',
      "The water data are for distilled water at 20 degrees, from Kedenburg and co-workers. The absorption follows from alpha = 4 pi k / lambda. Water absorption is the main loss in this design.",
      "Water: Kedenburg et al., Opt. Mater. Express 2, 1588 (2012), and its dataset")

# FDE screenshots: badge positions are pixels in fde_layout.png; values read from First run.lms
_H, _X, _Y = 540, 224, 244
_k = _H / 620
_W, _w2 = round(1050 * _k), round(_H * 356 / 374)
_b = "".join(f'<p style="position:absolute;left:{round(_X + px*_k) - 18}px;top:{round(_Y + py*_k) - 18}px;width:36px;height:36px;border-radius:18px;background:#FFFFFF;color:{BLUE};font-size:26px;line-height:36px;font-weight:700;text-align:center">{n}</p>'
             for n, px, py in [(1, 90, 205), (2, 276, 75), (3, 860, 493), (4, 622, 493)])
_c = "".join(f'<div class="met" style="padding:18px 22px"><h3 style="font-size:30px;line-height:1.2;color:{BLUE}">{a}</h3><p class="small" style="margin-top:6px">{t}</p></div>' for a, t in [
    ("1. Si_core", "silicon, 400 × 220 nm, light travels along x"), ("2. FDE solver", "a 5 × 5 µm slice across the core, filled with water"),
    ("3. Fine mesh", "2.5 nm steps in y and z around the core"), ("4. PML", "absorbing boundaries on all four sides")])
slide("fdesetup", "FDE model of the waveguide", "The solver works on one slice across the core, so the length of the bar does not matter.",
      f'<img src="{FIGS["fde_layout"][0]}" alt="Lumerical MODE window with four views of the model. The XY view shows the silicon core along x with the solver plane across it, and the YZ view shows the solver region with its absorbing boundaries and the fine mesh around the core" style="position:absolute;left:{_X}px;top:{_Y}px;width:{_W}px;height:{_H}px">'
      f'<img src="{FIGS["fde_objects"][0]}" alt="Lumerical Objects Tree listing the model with Si_core, FDE and mesh" style="position:absolute;left:{_X + _W + 44}px;top:{_Y}px;width:{_w2}px;height:{_H}px">'
      + _b + f'<div class="stats" style="left:128px;top:812px;width:1664px;grid-template-columns:repeat(4, 1fr);gap:20px">{_c}</div>',
      "These are screenshots of our Lumerical MODE file. The numbers in the views match the boxes below. The solver finds the modes of the cross-section, in the YZ plane. Water is the background material, so it surrounds the core on every side. The fine mesh resolves the edges of the core, where the field changes quickly. For the width sweep, a script changed the core width and repeated the calculation.")

# ---------------------------------------------------------------- 1.1
figslide("indices", "Effective index", f"{TE0} is held tightly in the core. {TM0} stays much closer to the water’s index.", "fig1",
         "Line chart of effective index against width: TE0 rises from 1.71 to 2.62, TM0 from 1.44 to 1.74",
         [(f"{TE0} at 400 nm", f"{NE} = 2.1766"), (f"{TM0} at 400 nm", f"{NE} = 1.5385"),
          ("Trend", "A wider core holds more of the light, so the index rises for both modes.")],
         "The dashed line marks the chosen width, 400 nm. The dotted line is the index of water: a mode must stay above it to be guided.")
figslide("groupindex", "Group index", "The group index sets the ring’s free spectral range and linewidth.", "fig2",
         "Line chart of group index against width: TE0 peaks near 4.7 at 340 nm, TM0 rises from 2.68 to 4.15",
         [(f"{TE0} at 400 nm", f"{NG_} = 4.602"), (f"{TM0} at 400 nm", f"{NG_} = 3.401"),
          ("Trend", f"{TE0} peaks near 340 nm and then falls. {TM0} rises over the whole range.")],
         "The group index enters the FSR, the linewidth and the resonance shift.")
figslide("singlemode", "Single-mode condition", "The first higher-order mode appears at a width of about 430 nm.", "fig4",
         "Two charts: index of the first higher-order mode, starting at the water index near 430 nm, and number of guided modes, 2 up to 420 nm and 3 from 440 nm",
         [("At 400 nm", f"Only {TE0} and {TM0} are guided, so the waveguide is single-mode for each polarization."),
          ("Margin", "About 30 nm of extra width can be tolerated before another mode appears."),
          ("Launch", f"Both polarizations are guided, so the input light must be launched in {TE0}.")],
         "The solver finds two guided modes at 420 nm and three at 440 nm. The cutoff at 430 nm comes from extending the higher-order mode’s index down to the index of water.")
figslide("waterpower", "Modal power in the water", f"{TM0} puts most of its light in the water. {TE0} keeps most of it in the silicon.", "fig3",
         "Line chart of power in water against width: at 400 nm it is 24 percent for TE0 and 67.3 percent for TM0",
         [(f"{TE0} at 400 nm", "24.0% in the water"), (f"{TM0} at 400 nm", "67.3% in the water"),
          ("Trend", "A narrower core pushes more light out into the water.")],
         "The fraction is the power flowing outside the silicon core divided by the total power of the mode.")

# 1.2
figslide("sensitivity", "Waveguide sensitivity", f"{TM0} has about three times the sensitivity of {TE0} at 400 nm.", "fig6",
         "Line chart of sensitivity against width: at 400 nm it is 0.387 for TE0 and 1.235 for TM0, and the loss-ratio check markers fall on the same curves",
         [(f"{TE0} at 400 nm", "0.387"), (f"{TM0} at 400 nm", "1.235"),
          ("Check", "The open markers come from the loss instead. They fall on the same curves.")],
         "Sensitivity was found by repeating the simulation with the water index shifted by plus and minus 0.002. A value above 1 is possible because the group index is much higher than the index of water.")
figslide("loss", "Water-absorption loss", "The mode that senses the water best also loses the most light to it.", "fig7",
         "Line chart of loss against width: at 400 nm it is 20.3 dB/cm for TE0 and 64.8 dB/cm for TM0. Bulk water is 52.5 dB/cm",
         [("At 400 nm", f"{TE0} 20.3 dB/cm, {TM0} 64.8 dB/cm."),
          ("A fixed trade-off", "Sensitivity divided by loss is 0.0191 per dB/cm for both modes, at every width we simulated."),
          ("What this means", f"In a ring limited by water absorption, {TM0} shifts more, but its dip is also wider.")],
         "At 400 nm the resonance shift is 130 nm per RIU for TE0 and 563 for TM0, a factor of 4.3. The TM0 linewidth is wider by about the same factor, so the two effects cancel.")
figslide("bend", "Bend loss and minimum radius", f"{TE0} can turn tightly. {TM0} needs a radius of more than 12 µm.", "fig8",
         "Log chart of bend loss against radius: TE0 falls from 0.40 dB/cm at 3 micrometres, TM0 is 18.2 dB/cm at 10 and 6.9 at 12",
         [("Criterion", "Bend loss no more than 10% of the water-absorption loss."),
          (f"{TE0}", "Meets it down to 3 µm (0.40 dB/cm, or 2%). At 5&nbsp;µm it is 0.14 dB/cm."),
          (f"{TM0}", "Meets it only just above 12 µm. No confined mode was found at 8 µm or less.")],
         "Open markers are lower bounds, because the simulation window does not capture all the radiated light there. At 5 micrometres the TE0 bend loss is under 1 percent of the absorption loss.")

# 1.3
_im, _w = fig("fig9", 128, 270, 560, "Line chart of sensitivity against width: the suspended waveguide is above the one on oxide for both modes at every width")
slide("suspended", "Suspended or on oxide?", f"For {TE0} at 400 nm, suspending the core raises the sensitivity 1.4 times.",
      _im + f'''<div style="position:absolute;left:{128+_w+48}px;top:270px;width:{1792-128-_w-48}px"><table class="tb"><tr><th style="width:44%">At 400 nm</th><th>Suspended</th><th>On oxide</th></tr>
<tr><td>{TE0} sensitivity</td><td><b>0.387</b></td><td>0.276</td></tr><tr><td>{TE0} power in water</td><td>24.0%</td><td>12.7%</td></tr><tr><td>{TE0} loss (dB/cm)</td><td>20.3</td><td>14.5</td></tr>
<tr><td>{TM0} sensitivity</td><td><b>1.235</b></td><td>0.508</td></tr><tr><td>{TM0} power in water</td><td>67.3%</td><td>27.8%</td></tr><tr><td>{TM0} loss (dB/cm)</td><td>64.8</td><td>26.7</td></tr></table>
<p class="txt" style="margin-top:28px">For {TE0} the gain is modest, because the loss also rises 1.4 times. It has to be weighed against a release etch and a fragile structure.</p></div>''',
      "Our answer to whether suspending is worth it: it gives a larger resonance shift, not a proportionally lower detection limit. The gain is bigger for TM0, 2.4 times. The oxide was modelled as semi-infinite, so leakage into the silicon substrate is not included.")
# Lumerical sweep plots of mode 2, suspended waveguide
_a, _wa = fig("mode2_te", 144, 296, 480, "Line chart of the TE polarization fraction of mode 2 against width: about 0.05 up to 600 nm, then 0.90 at 650 nm, rising to 0.99 at 1000 nm")
_b, _wb = fig("mode2_neff", 1046, 296, 480, "Line chart of the effective index of mode 2 against width: 1.44 at 300 nm, 1.69 at 600 nm, then a steeper rise to 2.40 at 1000 nm")
_h = "position:absolute;top:252px;width:730px;font-size:34px;line-height:1.2;text-align:center;color:" + BLUE
slide("modeswap", f"Mode 2 changes from {TM0} to TE<sub>1</sub>", f"Suspended waveguide: TE<sub>1</sub>’s index rises faster with width and overtakes {TM0} near 630 nm.",
      f'<h3 style="left:144px;{_h}">TE polarization fraction of mode 2</h3><h3 style="left:1046px;{_h}">Effective index of mode 2</h3>' + _a + _b +
      f'<p class="txt" style="position:absolute;left:128px;top:828px;width:1664px"><b>Suspended:</b> water above and below keeps the structure symmetric, so the two modes swap order without mixing. <b>On oxide:</b> they mix near this width, which causes the {TM0} dip at 650 nm. At our 400 nm width, mode 2 is still {TM0}.</p>',
      "Mode 2 is the mode with the second highest index. Up to 600 nm its TE fraction is about 0.05, so it is TM0. From 650 nm it is 0.90 or more, so it is TE1. The index curve gets steeper at the same place, because TE1 rises faster with width. These plots use steps of 50 nm. Our finer sweep, with 20 nm steps, puts the swap between 620 and 640 nm. The x axis is the width in metres, so 4e-07 is 400 nm.",
      "Lumerical MODE sweep in 50 nm steps. The width axis is in metres: 4e-07 is 400 nm.")

_a, _wa = fig("fig10", 128, 270, 510, "Line chart: power in water is higher for the suspended waveguide than on oxide for both modes")
_b, _wb = fig("fig11", 995, 270, 510, "Line chart: water-absorption loss is higher for the suspended waveguide than on oxide for both modes")
slide("suspended2", "Power in the water and loss, compared", "Suspending the core increases both, because more of the light is in the water.",
      _a + _b + f'<p class="txt" style="position:absolute;left:128px;top:822px;width:1664px"><b>Why {TM0} dips at 650 nm on oxide:</b> water above and oxide below make the structure asymmetric, so {TM0} mixes with TE<sub>1</sub>. The two modes there are only 22% and 59% TE, instead of nearly pure TM or TE. Our 400 nm suspended design is not affected.</p>',
      "The dip in TM0 on oxide at 650 nm is real. We repeated that run and got the same result: TM0 mixes with the next TE mode there, because the oxide makes the structure asymmetric. It does not affect our 400 nm design.")

# ---------------------------------------------------------------- polarization
slide("polarization", f"Choosing the polarization", "",
      f'''<div style="position:absolute;left:128px;top:240px;width:1664px"><table class="tb lg"><tr><th style="width:40%">Waveguide width 400 nm</th><th style="width:30%">{TE0}, chosen</th><th>{TM0}, first idea</th></tr>
<tr><td>Sensitivity</td><td>0.387</td><td><b>1.235</b></td></tr><tr><td>Water-absorption loss</td><td><b>20.3 dB/cm</b></td><td>64.8 dB/cm</td></tr>
<tr><td>Intrinsic Q (water loss only)</td><td><b>39,900</b></td><td>9,200</td></tr>
<tr><td>Sensitivity per unit loss</td><td>0.0191</td><td>0.0191</td></tr><tr><td>Bend loss at 5 µm</td><td><b>0.14 dB/cm</b></td><td>no confined mode found</td></tr>
<tr><td>Smallest usable radius</td><td><b>3 µm or less</b></td><td>just above 12 µm</td></tr></table></div>
<p class="big" style="position:absolute;left:128px;top:750px;width:1560px">{TM0} senses more, but it is too weakly confined for a tight bend. {TE0} allows a compact 5 µm ring and gives up little, since sensitivity per unit loss is the same.</p>''',
      "The initial waveguide results favoured TM0 because of its higher sensitivity. When we tried both in the 5 micrometre ring, TE0 performed better. This does not mean TM0 is worse in general: it would need a ring of about 15 micrometres. The intrinsic Q is 2 pi n_g / (lambda alpha), using the water-absorption loss only, so both modes are compared on the same basis. With the bend loss at 5 micrometres added, TE0 is 39,600, the value on the spectrum slide.")

# ---------------------------------------------------------------- summary
kp = [("400 × 220 nm", "Width × thickness"), ("TE<sub>0</sub>", "Polarization"), ("2.1766", f"Effective index {NE}"), ("4.602", f"Group index {NG_}"),
      ("0.387", f"Sensitivity ∂{NE}/∂n<sub>clad</sub>"), ("24.0%", "Modal power in water"), ("20.3 dB/cm", "Water-absorption loss"), ("5 µm", "Ring radius")]
slide("summary", "Phase 1 result: the chosen waveguide", "",
      '<div class="kpis">' + "".join(f'<div class="kpi"><p class="v">{a}</p><p class="k">{b}</p></div>' for a, b in kp) + "</div>",
      "These are the parameters carried into the ring design.", FDE)

# ---------------------------------------------------------------- Phase 2, from Deliverable2_Ring_Resonator.pptx
def table(head, body, widths, mark=None):
    """first column left, the others centred; mark = index of a highlighted row"""
    h = "".join(f'<th style="width:{w}%{"" if k == 0 else ";text-align:center"}">{a}</th>' for k, (a, w) in enumerate(zip(head, widths)))
    r = "".join(f'<tr{" style=" + chr(34) + "background:#FDE3D9" + chr(34) if n == mark else ""}>' +
                "".join(f'<td>{a}</td>' if k == 0 else f'<td style="text-align:center">{a}</td>' for k, a in enumerate(row)) + "</tr>"
                for n, row in enumerate(body))
    return f'<table class="tb tight"><tr>{h}</tr>{r}</table>'


def box(x, y, w, html):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px">{html}</div>'


def stats(x, y, w, items, cols):
    return (f'<div class="stats" style="left:{x}px;top:{y}px;width:{w}px;grid-template-columns:repeat({cols}, 1fr)">' +
            "".join(f'<div class="met"><p class="v">{a}</p><p class="k">{b}</p></div>' for a, b in items) + "</div>")


slide("design", "Design inputs: TE<sub>0</sub> waveguide and ring radius", "",
      box(128, 220, 960, table(["Parameter", "Chosen design", f"{TM0} (comparison)"], [
          ["Core width × thickness", "<b>400 × 220 nm</b>", "400 × 220 nm"], ["Polarization", f"<b>TE ({TE0})</b>", f"TM ({TM0})"],
          [f"Effective index {NE}", "<b>2.1766</b>", "1.5385"], [f"Group index {NG_}", "<b>4.602</b>", "3.401"],
          [f"Sensitivity ∂{NE}/∂n<sub>clad</sub>", "<b>0.387</b>", "1.235"], ["Modal power in water", "<b>24.0%</b>", "67.3%"],
          ["Water-absorption loss", "<b>20.3 dB/cm</b>", "64.8 dB/cm"]], [42, 29, 29]) +
          f'<p class="txt" style="margin-top:24px">Why {TE0} at 400 nm: single-mode (TE<sub>1</sub> cuts off near 430 nm), 3.2× less water absorption than {TM0}, and far lower bend loss. The ring’s intrinsic Q is set by water absorption, not by bending.</p>') +
      side(1144, 220, 648, [("Bend loss", "0.14 dB/cm at R = 5&nbsp;µm, under 1% of the 20.3&nbsp;dB/cm water loss, so the radius is not bend-limited."),
                            ("FSR and footprint", f"L = 2πR = 31.4 µm gives FSR = λ²/({NG_}L) = 16.6&nbsp;nm in a ring about 10 µm across."),
                            ("Resonance near 1550 nm", f"{NE}L = mλ with m = 44 gives a resonance at 1551.9 nm, about 2 nm from the laser.")]),
      "This slide links the waveguide from Phase 1 to the ring. The radius is a compromise between bend loss, free spectral range, footprint and having a resonance close to 1550 nm.")

# FDTD screenshots: badge positions are pixels in fdtd_layout.png
_H, _X, _Y = 540, 178, 244
_k = _H / 620
_W, _w2 = round(1250 * _k), round(_H * 294 / 368)
_b = "".join(f'<p style="position:absolute;left:{round(_X + px*_k) - 18}px;top:{round(_Y + py*_k) - 18}px;width:36px;height:36px;border-radius:18px;background:#FFFFFF;color:{BLUE};font-size:26px;line-height:36px;font-weight:700;text-align:center">{n}</p>'
             for n, px, py in [(1, 232, 142), (2, 385, 79), (3, 335, 146), (4, 461, 146), (5, 394, 199)])
_c = "".join(f'<div class="met" style="padding:18px 20px"><h3 style="font-size:30px;line-height:1.2;color:{BLUE}">{a}</h3><p class="small" style="margin-top:6px">{t}</p></div>' for a, t in [
    ("1. Source", f"launches {TE0} into the bus"), ("2. Bus", "straight, 400 nm wide"), ("3. Half ring", "R = 5 µm, 263&nbsp;nm from the bus"),
    ("4. “through”", "monitor: t², power that stays in the bus"), ("5. “arc”", "monitor: κ², power that enters the ring")])
slide("fdtdsetup", "FDTD model of the coupler", "Only the coupling region is simulated: the bus and half of the ring, in water.",
      f'<img src="{FIGS["fdtd_layout"][0]}" alt="Lumerical FDTD window with four views of the model. The XY view shows the straight bus above a half ring, with the source on the left, the through monitor on the right and the arc monitor across the ring" style="position:absolute;left:{_X}px;top:{_Y}px;width:{_W}px;height:{_H}px">'
      f'<img src="{FIGS["fdtd_objects"][0]}" alt="Lumerical Objects Tree listing mesh, source, through, fields, index and ring_group with ring, arc, stub 1 and stub 2" style="position:absolute;left:{_X + _W + 44}px;top:{_Y}px;width:{_w2}px;height:{_H}px">'
      + _b + f'<div class="stats" style="left:128px;top:812px;width:1664px;grid-template-columns:repeat(5, 1fr);gap:20px">{_c}</div>',
      "These are screenshots of our Lumerical FDTD file. The numbers in the XY view match the boxes below. The source sends TE0 along the bus. The through monitor gives t squared and the arc monitor gives kappa squared. The orange frame is the simulation region with its absorbing boundaries. The two straight stubs carry the light from the half ring out through the boundary, so it does not reflect back. The full ring response comes from the analytical model and INTERCONNECT, which use these coupling values.")

_im, _w = fig("mate_coupler", 112, 204, 690, "Two charts against gap: power coupling falls from 0.084 at 150 nm to 0.0083 at 300 nm on a log scale, and through coupling t rises. Critical coupling is marked near 264 nm")
slide("ringcoupler", "Directional coupler: κ² vs bus–ring gap", "",
      _im + box(880, 220, 912, table(["Gap (nm)", "κ²", "t²"], [["150", "0.0836", "0.9163"], ["200", "0.0386", "0.9613"], ["250", "0.0179", "0.9820"],
                                                                     ["263 (at 1550 nm)", "0.0150", "0.9848"], ["300", "0.0083", "0.9915"]], [40, 30, 30], mark=3) +
          f'<p class="small" style="margin-top:14px">FDTD ({TE0}, w = 400 nm, R = 5 µm, 25 nm mesh) at 1548.4 nm. The 263 nm row is read at 1550 nm. κ² + t² ≥ 0.9998 in every run.</p>'
          '<ul class="bul" style="margin-top:22px"><li>The evanescent tails overlap less as the gap grows: κ² ∝ exp(−gap/L<sub>d</sub>) with L<sub>d</sub> ≈ 65 nm, so each extra 50 nm cuts κ² by about 2.2×.</li>'
          '<li>The log plot is a straight line, and κ² + t² ≈ 1 shows that radiation and reflection are negligible.</li></ul>'),
      "The round points are FDTD results and the line is interpolated. The highlighted row is the gap we chose. Critical coupling is at about 264 nm by interpolation, so 263 nm is very close to it.")

slide("ringformula", "Ring model and critical coupling", "",
      """<div style="position:absolute;left:128px;top:220px;width:1064px;height:252px;box-sizing:border-box;background:#EAF2F9;border-radius:16px;padding:32px 0 0">
<div style="display:flex;align-items:center;justify-content:center;gap:28px">
<p style="font-size:50px;font-weight:700;color:#0B5F9F;white-space:nowrap">T(λ) =</p>
<div style="width:640px"><p style="font-size:44px;font-weight:700;color:#0B5F9F;text-align:center;white-space:nowrap">a² − 2at cos φ + t²</p><hr style="border:none;border-top:3px solid #0B5F9F;margin:8px 0"><p style="font-size:44px;font-weight:700;color:#0B5F9F;text-align:center;white-space:nowrap">1 − 2at cos φ + a²t²</p></div></div>
<p style="font-size:32px;text-align:center;margin-top:16px;white-space:nowrap">φ = 2πn<sub>eff</sub>L/λ, &nbsp; L = 2πR</p></div>""" +
      box(128, 496, 1064, """<table class="tb tight"><tr><th style="width:17%">Term</th><th>Meaning</th></tr>
<tr><td>T</td><td>power transmission at the through port</td></tr><tr><td>a</td><td>round-trip amplitude: a = 10<sup>−αL/20</sup>, a = 1 means no loss</td></tr>
<tr><td>t</td><td>self-coupling, the amplitude that stays in the bus; κ² = 1 − t²</td></tr><tr><td>φ</td><td>round-trip phase; resonance when φ = 2πm</td></tr>
<tr><td>n<sub>eff</sub>(λ)</td><td>n<sub>eff</sub> + (n<sub>eff</sub> − n<sub>g</sub>)(λ − λ<sub>0</sub>)/λ<sub>0</sub>, so the FSR follows n<sub>g</sub></td></tr></table>""") +
      stats(1224, 220, 568, [("a = 0.9926", "20.45 dB/cm over L = 31.4 µm is 0.064&nbsp;dB per round trip"), ("κ² = 1.47%", "critical coupling needs t = a, so κ²&nbsp;=&nbsp;1&nbsp;−&nbsp;a²"),
                             ("gap ≈ 263 nm", "from the κ²(gap) curve; check run: κ²&nbsp;=&nbsp;1.50%, t = 0.9924")], 1),
      "At resonance the cosine is 1, so T becomes (a minus t) squared over (1 minus at) squared. It falls to zero when t equals a, which is critical coupling. The loss of 20.45 dB/cm is water absorption plus bend loss.")

_im, _w = fig("mate_spectrum", 112, 210, 670, "Transmission from 1530 to 1570 nm with dips at 1535.45, 1551.93 and 1568.77 nm, and close-ups of the 1551.93 nm dip on linear and dB scales")
slide("ringspectrum", "Analytical spectrum in pure water", "",
      _im + stats(928, 220, 864, [("16.66 nm", f"FSR = λ²/({NG_}L)"), ("80 pm", "FWHM at t = 0.9924"), ("1.95 × 10<sup>4</sup>", "loaded Q = λ/FWHM"),
                                  ("3.96 × 10<sup>4</sup>", f"intrinsic Q = 2π{NG_}/(λα)")], 2) +
      stats(928, 566, 864, [("ER ≈ 36 dB", "slightly over-coupled (t &lt; a); exact t = a gives T → 0")], 1) +
      '<p class="txt" style="position:absolute;left:928px;top:744px;width:864px">The 1550 nm laser sits 1.93 nm (about 24 linewidths) from the dip, so T ≈ 1 at the 0 wt% reference.</p>',
      "Loaded Q is about half the intrinsic Q, which is what critical coupling should give. At this radius the 1550 nm laser is far from the dip. The operating point is chosen in Phase 3.")

# INTERCONNECT screenshots
_H, _Y = 550, 244
_w1, _w2 = round(_H * 480 / 460), round(_H * 265 / 440)
_x2 = 128 + _w1 + 36
_x3 = _x2 + _w2 + 36
_c = "".join(f'<div class="met" style="padding:18px 24px"><h3 style="font-size:30px;line-height:1.2;color:{BLUE}">{a}</h3><p class="small" style="margin-top:6px">{t}</p></div>' for a, t in [
    ("ONA_1", "optical network analyzer: sends light in and measures what comes back"), ("RING_1", "single-bus ring: port 1 is the input, port 2 is the through port"),
    ("Result", "input 1 against wavelength gives the transmission spectrum")])
slide("icsetup", "INTERCONNECT circuit", "The whole ring is one block, set with our FDE and FDTD values.",
      f'<img src="{FIGS["ic_circuit"][0]}" alt="INTERCONNECT circuit: the output of the optical network analyzer ONA_1 goes to port 1 of RING_1, and port 2 returns to input 1 of the analyzer" style="position:absolute;box-sizing:border-box;border:2px solid #C9D6E2;left:128px;top:{_Y}px;width:{_w1}px;height:{_H}px">'
      f'<img src="{FIGS["ic_properties"][0]}" alt="INTERCONNECT Property View of the root element, listing the general circuit settings" style="position:absolute;box-sizing:border-box;border:2px solid #C9D6E2;left:{_x2}px;top:{_Y}px;width:{_w2}px;height:{_H}px">'
      + box(_x3, _Y, 1792 - _x3, table(["RING_1 setting", "Value", "From"], [
          ["Length L", "31.416 µm", "2πR"], [f"Index {NE}", "2.1766", "FDE"], [f"Group index {NG_}", "4.602", "FDE"],
          ["Loss", "20.45 dB/cm", "FDE"], ["Coupling κ²", "0.0150", "FDTD"]], [42, 34, 24]) +
          '<p class="small" style="margin-top:20px">The loss is water absorption plus bend loss. The panel on the left shows the general settings of the circuit. The ring’s own values are in this table.</p>')
      + f'<div class="stats" style="left:128px;top:822px;width:1664px;grid-template-columns:repeat(3, 1fr);gap:24px">{_c}</div>',
      "These are screenshots of our INTERCONNECT file. The analyzer sends light into port 1 of the ring and reads what comes out of port 2. The index, group index and loss come from the FDE mode solver, and the coupling comes from the FDTD run on the coupler. The next slide compares the result with the analytical model.")

_im, _w = fig("mate_interconnect", 112, 210, 670, "INTERCONNECT and analytical spectra lie on top of each other, over the full range and in a close-up of the 1551.93 nm dip")
slide("interconnect", "Verification in INTERCONNECT", "",
      _im + box(928, 220, 864, table(["Quantity", "Analytical", "INTERCONNECT"], [
          ["Resonance (nm)", "1551.93", "1551.93"], ["FSR (nm)", "16.66", "16.66"], ["FWHM (pm)", "79.6", "79.3"],
          ["Q<sub>L</sub>", "1.95 × 10<sup>4</sup>", "1.96 × 10<sup>4</sup>"], ["Q<sub>i</sub>", "3.96 × 10<sup>4</sup>", "3.96 × 10<sup>4</sup>"],
          ["T<sub>min</sub>", "2.6 × 10<sup>−4</sup>", "1.3 × 10<sup>−4</sup>"], ["Extinction ratio (dB)", "35.8", "38.9"]], [38, 31, 31]) +
          f'<p class="small" style="margin-top:16px">INTERCONNECT single-bus ring: κ² = 0.0150, L = 31.416 µm, {NE} = 2.1766, {NG_} = 4.602, 20.45 dB/cm. Metrics come from a Lorentzian fit of the 20,000-point spectrum. Q<sub>i</sub> uses the over-coupled branch, 2Q<sub>L</sub>/(1 − √T<sub>min</sub>). With the same κ² the analytical ER is 39.4 dB, so the 3 dB gap comes from the 4th digit of t.</p>'),
      "The two agree on the resonance, FSR, linewidth and Q. The extinction ratio differs by 3 dB because, this close to critical coupling, the depth of the dip is very sensitive to the fourth digit of t.")

slide("ringsummary", "Phase 2 result: the ring in pure water", "",
      stats(128, 230, 1664, [("R = 5 µm", "ring radius, L = 31.4 µm, FSR&nbsp;16.6&nbsp;nm"), ("263 nm", f"critical-coupling gap, {TE0} in water"),
                             ("1.95 × 10<sup>4</sup>", "loaded Q, FWHM ≈ 80 pm"), ("36–39 dB", "extinction ratio, analytical and INTERCONNECT")], 4) +
      '<h3 style="position:absolute;left:128px;top:500px;width:1664px;font-size:40px;line-height:1.2;color:#0B5F9F">What this sets up for the sensor</h3>'
      f'<ul class="bul" style="position:absolute;left:128px;top:570px;width:1664px;font-size:34px"><li>Resonance at 1551.93 nm: the 1550 nm laser is 1.93 nm (about 24 linewidths) away, so T ≈ 1 in pure water.</li>'
      '<li>The analytical model and INTERCONNECT agree on resonance, FSR, FWHM and Q. Only the extinction ratio differs slightly.</li>'
      f'<li>Next, Phase 3: {NE}(C) for NaCl, the resonance shift in nm/wt%, and the operating point for the 1550 nm intensity readout.</li></ul>',
      "These are the ring results carried into the salt response.")

# ---------------------------------------------------------------- next + refs
slide("next", "What is left", "",
      '''<div style="position:absolute;left:128px;top:250px;width:1664px"><table class="tb lg"><tr><th style="width:24%">Phase</th><th>Task</th></tr>
<tr><td><b>3. Salt response</b></td><td>Find n(C) for NaCl solution at 1550 nm in the literature</td></tr>
<tr><td><b>3. Salt response</b></td><td>Plot the resonance shift and the power at 1550 nm from 0 to 5 wt%</td></tr>
<tr><td><b>3. Salt response</b></td><td>Choose the operating point relative to 1550 nm</td></tr>
<tr><td><b>4. Fabrication</b></td><td>Process flow: oxide release, drying without stiction, and supports</td></tr></table></div>''',
      "The radius and the operating point depend on each other, so they will be fixed together in Phase 3. One nanometre of radius moves the resonance by about 0.15 nm, so a real device would also need tuning.")
slide("references", "References", "",
      '''<div class="refs"><p>S. Kedenburg, M. Vieweg, T. Gissibl and H. Giessen, “Linear refractive index and absorption measurements of nonlinear optical liquids in the visible and near-infrared spectral region,” <i>Optical Materials Express</i> 2(11), 1588 (2012). <a href="https://doi.org/10.1364/OME.2.001588">doi.org/10.1364/OME.2.001588</a></p>
<p>S. Kedenburg, M. Vieweg, T. Gissibl and H. Giessen, “Media 1: Linear refractive index and absorption measurements of nonlinear optical liquids in the visible and near-infrared spectral region,” Optica Publishing Group, dataset (2017). <a href="https://doi.org/10.1364/OME.2.001588.m001">doi.org/10.1364/OME.2.001588.m001</a></p>
<p>Silicon and silica: “Si (Silicon) - Palik” and “SiO2 (Glass) - Palik,” Ansys Lumerical material database.</p>
<p>Simulation: Ansys Lumerical MODE 2024 R1 (FDE).</p></div>''',
      "The water index and absorption come from the Kedenburg paper and its dataset.")

slide("lossformulas", "Loss and Q formulas used in Deliverable 1", "",
      box(128, 220, 1664, table(["Quantity", "Formula", "Result at 400 nm", "Used in"], [
          ["Loss of a mode (dB/cm)", f"α = 10 log<sub>10</sub>(e) · 4π Im({NE}) / λ / 100", f"{TE0} 20.3, {TM0} 64.8", "scripts 1.1, 1.2, 1.3"],
          ["Bulk water loss (dB/cm)", "α<sub>water</sub> = 10 log<sub>10</sub>(e) · 4πk / λ / 100", "52.5", "plots 1.1, 1.2, 1.3"],
          ["Bend loss (dB/cm)", "α<sub>bend</sub>(R) = α<sub>total</sub>(R) − α<sub>straight</sub>", f"{TE0} 0.14 at R = 5 µm", "bend script 1.2"],
          ["Loss of one 90° bend (dB)", "α<sub>bend</sub> · (πR / 2) · 100", f"{TE0} 1.1 × 10<sup>−4</sup> at 5 µm", "bend script 1.2"],
          ["Bend loss limit (dB/cm)", "α<sub>bend</sub> ≤ 0.1 · α<sub>straight</sub>", f"{TE0} 2.0, {TM0} 6.5", "bend plot 1.2"],
          ["Sensitivity check", "S ≈ α / α<sub>water</sub>", f"{TE0} 0.387, {TM0} 1.235", "plots 1.2, 1.3"],
          ["Intrinsic quality factor", f"Q<sub>i</sub> = 2π {NG_} / (λ α)", f"{TE0} 39,900, {TM0} 9,200", "table 1.4"]], [22, 36, 23, 19])) +
      f'<ul class="bul" style="position:absolute;left:128px;top:722px;width:1664px;font-size:28px;line-height:1.25"><li>10 log<sub>10</sub>(e) = 4.343 converts the power loss to dB. Dividing by 100 changes “per metre” to “per cm”.</li>'
      f'<li>Im({NE}) is the imaginary part of the effective index, found by the FDE solver. λ = 1550 nm and R are in metres.</li>'
      '<li>k = 1.49 × 10<sup>−4</sup> is the extinction coefficient of water. 4πk/λ = 12.1 cm<sup>−1</sup>.</li>'
      '<li>α<sub>straight</sub> is the loss of the same mode with no bend, so it is water absorption only.</li>'
      '<li>Q<sub>i</sub> uses water absorption only. Here α must be in 1/m: multiply the dB/cm value by 100 / 4.343.</li></ul>',
      "This is a backup slide for questions. The first formula is the one inside the Lumerical scripts. The solver gives a complex effective index, and its imaginary part gives the loss. The bend loss is the difference between the bent and the straight waveguide. The sensitivity row is a check: the loss ratio gives the same sensitivity as changing the water index directly. The intrinsic Q follows from the loss and the group index: more loss means a lower Q.")

# ---------------------------------------------------------------- css, index, preview
css = f'''body {{ font-family: 'Carlito', Calibri, Arial, sans-serif; color: {BODY}; }}
section {{ padding: 108px 128px 128px; counter-increment: page; background: {BG}; }}
.bg {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
h1, h2, h3 {{ font-family: 'Carlito', Calibri, Arial, sans-serif; font-weight: 700; color: {INK}; margin: 0; }}
p {{ margin: 0; }}
h2 {{ font-size: 56px; line-height: 1.1; font-style: italic; text-align: center; }}
h1 {{ position: absolute; left: 192px; top: 450px; width: 1536px; font-size: 72px; line-height: 1.1; font-style: italic; text-align: center; text-shadow: 3px 3px 4px #C0C0C0; }}
.lead {{ position: absolute; left: 192px; top: 640px; width: 1536px; font-size: 36px; line-height: 1.3; text-align: center; }}
.course {{ position: absolute; left: 1006px; top: 770px; width: 802px; font-size: 40px; line-height: 1.2; font-weight: 700; font-style: italic; text-align: center; color: {BLUE}; }}
.names {{ position: absolute; left: 1006px; top: 832px; width: 802px; font-size: 32px; line-height: 1.35; font-weight: 700; text-align: center; color: {BLUE}; }}
.sub {{ font-size: 34px; line-height: 1.25; color: {BODY}; margin-top: 14px; text-align: center; }}
.big {{ font-size: 38px; line-height: 1.35; color: {BODY}; }}
.txt {{ font-size: 32px; line-height: 1.35; }}
.lb {{ position: absolute; font-size: 28px; line-height: 1.2; white-space: nowrap; }}
.foot {{ position: absolute; bottom: 48px; font-size: 26px; line-height: 1.2; color: {BODY}; }}
.num {{ left: 1752px; bottom: 32px; width: 136px; font-size: 36px; text-align: right; }}
.num::before {{ content: counter(page); }}
.side {{ position: absolute; display: flex; flex-direction: column; gap: 24px; }}
.pt {{ background: {PANEL}; border-radius: 16px; padding: 24px 28px; }}
.pt h3 {{ font-size: 36px; line-height: 1.2; color: {BLUE}; }}
.pt p {{ font-size: 32px; line-height: 1.3; margin-top: 8px; }}
.tb {{ font-size: 30px; color: #3A3A3B; width: 100%; }}
.lg {{ font-size: 34px; }}
th, td {{ padding: 14px 20px; }}
a {{ color: {BLUE}; }}
.steps {{ position: absolute; left: 128px; top: 310px; width: 1664px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 24px; }}
.step {{ background: {PANEL}; border-radius: 16px; padding: 32px 28px; }}
.step .n {{ font-size: 52px; line-height: 1.1; font-weight: 700; color: {BLUE}; }}
.step h3 {{ font-size: 36px; line-height: 1.2; margin-top: 16px; color: {BLUE}; }}
.step .t {{ font-size: 30px; line-height: 1.35; margin-top: 12px; }}
.kpis {{ position: absolute; left: 128px; top: 290px; width: 1664px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 32px; }}
.kpi {{ background: {PANEL}; border-radius: 16px; padding: 56px 32px; }}
.kpi .v {{ font-size: 58px; font-weight: 700; line-height: 1.2; color: {BLUE}; white-space: nowrap; }}
.kpi .k {{ font-size: 32px; line-height: 1.3; margin-top: 12px; }}
.terms {{ position: absolute; left: 128px; top: 570px; width: 1664px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px; }}
.term {{ background: {PANEL}; border-radius: 16px; padding: 28px; }}
.term .v {{ font-size: 46px; font-weight: 700; line-height: 1.3; color: {BLUE}; white-space: nowrap; }}
.term h3 {{ font-size: 34px; line-height: 1.2; margin-top: 8px; }}
.term .t {{ font-size: 30px; line-height: 1.35; margin-top: 8px; }}
.mets {{ position: absolute; display: flex; flex-direction: column; gap: 20px; }}
.fig {{ position: absolute; box-sizing: border-box; padding: 16px; }}
.met {{ background: {PANEL}; border-radius: 16px; padding: 22px 24px; }}
.met .v {{ white-space: nowrap; font-size: 44px; font-weight: 700; line-height: 1.2; color: {BLUE}; }}
.met .k {{ font-size: 30px; line-height: 1.3; margin-top: 4px; }}
.stats {{ position: absolute; display: grid; gap: 24px; }}
.small {{ font-size: 26px; line-height: 1.3; }}
.tight {{ font-size: 28px; }}
.tight th, .tight td {{ padding: 11px 18px; }}
.bul {{ margin: 0; padding-left: 36px; font-size: 30px; line-height: 1.35; }}
.bul li {{ margin-bottom: 14px; }}
.bul li::marker {{ color: {BLUE}; }}
.refs {{ position: absolute; left: 128px; top: 260px; width: 1640px; display: flex; flex-direction: column; gap: 36px; }}
.refs p {{ font-size: 34px; line-height: 1.4; }}
'''
(P / "deck.css").write_text(css, encoding="utf-8")
FONT = "https://fonts.googleapis.com/css2?family=Carlito:ital,wght@0,400;0,700;1,400;1,700&display=swap"
index = {
    "createdOnFiles": {"v": 1, "at": "2026-12-22T19:08:09Z"}, "lists": "css",
    "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "Suspended silicon microring salt sensor",
    "order": order, "cover": "cover",
    "sections": {"s1": {"description": "What the sensor does and how it was simulated", "start": "cover"},
                 "s2": {"description": "Phase 1: choosing the waveguide", "start": "indices"},
                 "s3": {"description": "Phase 2: the ring in pure water", "start": "design", "before": "next", "seq": 0},
                 "s4": {"description": "Remaining work and references", "start": "next", "before": None}},
    "faces": {"carlito": {"family": "Carlito", "href": FONT}}, "attachments": {},
    "designSystems": []}
# same layout as the slide editor writes: "v" first, then sorted keys
(P / "deck.json").write_text(json.dumps({"v": 5, **json.loads(json.dumps(index, sort_keys=True))}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

base = '''* { margin:0 } body { font:32px/1.2 sans-serif } body > section { width:1920px; height:1080px; overflow:hidden; box-sizing:border-box; position:relative }
aside { display:none } table { width:100%; border-collapse:separate; border-spacing:0; border:solid #0003; border-width:2px 0 0 2px }
th,td { padding:.35em .6em; text-align:left; border:solid #0003; border-width:0 2px 2px 0 }
table[data-cells], table[data-cells] th, table[data-cells] td { border:none }
body > section { isolation:isolate } .bg { z-index:-1 }'''
import sys
if len(sys.argv) > 1:
    prev = Path(sys.argv[1])
    allsl = [(P / "slides" / f"{i}.html").read_text(encoding="utf-8") for i in order]
    for u, f, _, _ in FIGS.values():
        allsl = [s.replace(u, (DATA / f).as_uri()) for s in allsl]
    allsl = [s.replace(BG_COVER, (HERE / "figures/bg_cover.png").as_uri()).replace(BG_PAGE, (HERE / "figures/bg_page.png").as_uri()) for s in allsl]
    for n in range(0, len(allsl), 4):
        (prev / f"p{n//4}.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="{FONT}"><style>{base}\n{css}'
                                            f'body{{counter-reset:page {n}}}</style><body>' + "".join(allsl[n:n + 4]), encoding="utf-8")
print(len(order), "slides:", ", ".join(order))
