"""Line plot with calligraphic data lines (no edge) at several pen angles: python3 line_nib_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import make_icons as m, calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 30)
ANGLES = (0, 8, 17, 21, 30, 45, 50, 60)
page = Image.new("RGB", (2*660+20, 4*530+20), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, a in enumerate(ANGLES):
    cp.LINE_NIB = a   # data lines only; axes stay at cp.PLOT_NIB
    svg = out/f"line-nib{a:02d}.svg"
    svg.write_text(cp.line_plot(f"Pen angle {a}°", pen="nib", w=8, edge=0, wob=1.0).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    im = Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS)
    x, y = 20+(i % 2)*660, 20+(i//2)*530
    page.paste(im, (x, y)); dr.text((x, y+465), f"{a}°", font=F, fill="#222")
page.save(out/"preview-line-nib-angles.png")
