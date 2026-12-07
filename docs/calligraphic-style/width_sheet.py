"""Locked proportions: solid/dashed/dotted at three line widths. python3 width_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
page = Image.new("RGB", (20+660, 20+3*530), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, w in enumerate((6, 9, 13)):
    svg = out/f"width-{w}.svg"
    svg.write_text(cp.line_plot(f"Line width {w}", series_dash=["solid", "dashed", "dotted"], w=w).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (20, 20+i*530))
    dr.text((20, 488+i*530), f"w = {w}" + (" (default)" if w == 9 else ""), font=F, fill="#222")
page.save(out/"preview-widths.png")
