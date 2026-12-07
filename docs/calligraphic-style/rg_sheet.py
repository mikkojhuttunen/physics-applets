"""Red/green rule demo: python3 rg_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 26)
figs = [("lines-auto", cp.line_plot("Rule 1", n=4), "1: no styles asked, green gets dashed"),
        ("lines-solid", cp.line_plot("Rule 2", n=5, series_dash=["solid"]*5), "2: all asked solid, green made dashed"),
        ("lines-mixed", cp.line_plot("Rule 3", n=4, series_dash=["solid", "dashed", "dotted", "dashed"]), "3: green asked dashed like red, moved"),
        ("bars", cp.grouped_bars("Rule 4", n=4), "4: green bars cross-hatched")]
page = Image.new("RGB", (20+2*660, 20+2*520), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, (k, f, note) in enumerate(figs):
    svg = out/f"rg-{k}.svg"; svg.write_text(f.svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    x, y = 20+(i % 2)*660, 20+(i//2)*520
    page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (x, y))
    dr.text((x, y+466), note, font=F, fill="#222")
page.save(out/"preview-red-green-rule.png")
