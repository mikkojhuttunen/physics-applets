"""Colour-bar looks on a heatmap and a colour plot: python3 cbar_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
V = [("B1", "smooth gradient", "gradient"), ("B2", "stepped bands, no gaps", "bands")]
page = Image.new("RGB", (20+2*660, 20+len(V)*530), "#e9e7ee"); dr = ImageDraw.Draw(page)
for r, (k, name, st) in enumerate(V):
    y = 20+r*530
    for c, (tag, fn) in enumerate((("heatmap", cp.heatmap), ("colorplot", cp.colorplot))):
        svg = out/f"{k}-{tag}.svg"; svg.write_text(fn(f"{k} {tag}", cbar=st).svg())
        subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
        page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (20+c*660, y))
    dr.text((20, y+466), f"{k}: {name}", font=F, fill="#222")
page.save(out/"preview-colorbars.png")
