"""Line-plot look comparison: python3 line_compare.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
V = [("A", "calligraphic + black edge (old)", dict(pen="nib", w=7, edge=5, wob=1.3)),
     ("B", "calligraphic, no edge",            dict(pen="nib", w=8, edge=0, wob=1.0)),
     ("C", "round pen + black edge",           dict(pen="round", w=5, edge=4, wob=0.8)),
     ("D", "round pen, no edge",               dict(pen="round", w=6, edge=0, wob=0.8)),
     ("E", "round pen, no edge, smooth",       dict(pen="round", w=5, edge=0, wob=0)),
     ("F", "thin calligraphic, no edge",       dict(pen="nib", w=5, edge=0, wob=0.8))]
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 30)
page = Image.new("RGB", (2*660+20, 3*530+20), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, (k, name, st) in enumerate(V):
    svg = out/f"line-{k}.svg"; svg.write_text(cp.line_plot(f"Line plot {k}", **st).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    im = Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS)
    page.paste(im, (20+(i % 2)*660, 20+(i//2)*530)); dr.text((20+(i % 2)*660, 485+(i//2)*530), f"{k}: {name}", font=F, fill="#222")
page.save(out/"preview-line-compare.png")
