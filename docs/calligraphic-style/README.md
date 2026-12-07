# Calligraphic style for plots

Hand-drawn broad-nib look on cream paper (#fffbf2), ink #26222e, font Comic Relief. All example data are random and marked so.

Run `python3 calli_plots.py plots [line_angle] [axes_angle]` (needs numpy, Pillow, rsvg-convert).

## Current settings
- Pen angle: data lines 0°, axes / ticks / outlines 45°. Icons use 40° (`make_icons.py`).
- Data lines: calligraphic pen, width 9, no black edge, light hand wobble; axes and gridlines only slightly wobbly.
- Line styles: solid, dashed, dotted, dashdot, longdash. Dots are flat pen dabs at 65 % size. Dash lengths, gaps and dots scale with the line width.
- Colours (palette P4): blue #3d8ef5, red #d62020, purple #9c27b0, green #2e7d32, amber #c47f00. Sequential: one blue ramp; diverging: blue / grey / orange.
- Red/green rule: red and green series always get different line styles (automatic in `line_plot`, and `Fig.svg()` raises `RedGreenError` otherwise); green bars are cross-hatched.
- Colour bars: one plain rectangle; smooth gradient by default, stepped bands (`cbar="bands"`) when exact levels matter.

## Files
- `calli_plots.py` style and the nine example plots (`plots/`).
- Comparison sheets (`previews/`): `line_compare.py`, `line_nib_sheet.py`, `dash_sheet.py`, `dot_sheet.py`, `mix_sheet.py`, `dotsize_sheet.py`, `palette_sheet.py`, `width_sheet.py`, `rg_sheet.py`, `cbar_sheet.py`.
- `make_icons.py` is a copy of the icon generator (the pen and wobble helpers are imported from it).
