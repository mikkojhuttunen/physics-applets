"""Dashed and dotted line looks: python3 dash_sheet.py outdir [nib_angle]"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import make_icons as m, calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
cp.LINE_NIB = float(sys.argv[2]) if len(sys.argv) > 2 else 0
ANG = cp.LINE_NIB
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
ROUND = dict(pen="round", w=6, edge=0, wob=0.8)
NIBP = dict(pen="nib", w=9, edge=0, wob=0.8)
MIX = ["solid", "dashed", "dotted"]
V = [("R1", "round pen, dashed", ROUND, dict(dash="dashed")),
     ("C1", f"calligraphic {ANG:g}°, dashed", NIBP, dict(dash="dashed")),
     ("R2", "round pen, dotted", ROUND, dict(dash="dotted")),
     ("C2", f"calligraphic {ANG:g}°, dotted", NIBP, dict(dash="dotted")),
     ("R3", "round pen, dash-dot", ROUND, dict(dash="dashdot")),
     ("C3", f"calligraphic {ANG:g}°, dash-dot", NIBP, dict(dash="dashdot")),
     ("R4", "round pen, solid / dashed / dotted", ROUND, dict(series_dash=MIX)),
     ("C4", f"calligraphic {ANG:g}°, solid / dashed / dotted", NIBP, dict(series_dash=MIX))]
page = Image.new("RGB", (2*660+20, 4*530+20), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, (k, name, pen, extra) in enumerate(V):
    svg = out/f"line-{k}.svg"
    svg.write_text(cp.line_plot(f"Line plot {k}", **pen, **extra).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    im = Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS)
    x, y = 20+(i % 2)*660, 20+(i//2)*530
    page.paste(im, (x, y)); dr.text((x, y+465), f"{k}: {name}", font=F, fill="#222")
page.save(out/"preview-dashes.png")
