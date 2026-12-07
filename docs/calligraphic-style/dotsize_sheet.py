"""Solid, dashed and dotted together, for each dot shape: python3 mix_sheet.py outdir"""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
import os
SIZES = [0.55, 0.65, 0.75, 0.85, 1.0, 1.15]
V = [(f"S{i+1}", f"D4 pen dab, dot size {s:.0%}" + (" (current)" if s == 1 else ""), ("dab-0", s)) for i, s in enumerate(SIZES)]
MIX = ["solid", "dashed", "dotted"]
def zoom(dot):   # three waves: solid, dashed, dotted
    f = cp.Fig("", 7)
    for i, (dash, col) in enumerate(zip(MIX, cp.CAT)):
        pts = [(20+x, 150+i*95+38*math.sin(x/50)) for x in range(0, 381, 3)]
        f.dataline(pts, col, w=9, dot=dot[0], dotsize=dot[1], dash=dash)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="460" height="460" viewBox="40 90 320 320">'
            f'<rect x="0" y="0" width="460" height="460" fill="{cp.PAPER}"/>{"".join(f.out)}</svg>')
page = Image.new("RGB", (20+640+20+460+20, 20+len(V)*520), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, (k, name, dot) in enumerate(V):
    svg = out/f"size-{k}.svg"
    svg.write_text(cp.line_plot(f"Dot size {k}", series_dash=MIX, dot=dot[0], dotsize=dot[1]).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    z = out/f"size-{k}-zoom.svg"; z.write_text(zoom(dot))
    subprocess.run(["rsvg-convert", "-w", "460", "-h", "460", str(z), "-o", str(z.with_suffix(".png"))], check=True)
    y = 20+i*520
    page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (20, y))
    page.paste(Image.open(z.with_suffix(".png")).convert("RGB"), (680, y))
    dr.text((20, y+468), f"{k}: {name}", font=F, fill="#222"); dr.text((680, y+468), "zoom", font=F, fill="#666")
page.save(out/"preview-dotsize.png")
