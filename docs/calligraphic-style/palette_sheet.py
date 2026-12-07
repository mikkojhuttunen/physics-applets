"""Blue / red / purple / green palette options: python3 palette_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
f2 = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf", 20)
# order blue, red, purple, green keeps red and green apart (validated on the plot paper)
P = [("P1", "Classic",  ["#2f7de1", "#d81e1e", "#7b2fbf", "#1e7b34"], "all checks pass, red/green CVD ΔE 8.5"),
     ("P2", "Bright",   ["#3a8ff0", "#e31a1c", "#8e44c9", "#2a8a3e"], "red/green CVD ΔE 6.7: needs line styles"),
     ("P3", "Deep",     ["#2c6fd1", "#c41e2a", "#6a2ca0", "#1d6b33"], "red/green CVD ΔE 7.2: needs line styles"),
     ("P4", "Material", ["#3d8ef5", "#d62020", "#9c27b0", "#2e7d32"], "red/green CVD ΔE 7.0: needs line styles")]
STY = ["solid", "dashed", "dotted", "dashdot"]
page = Image.new("RGB", (20+2*660, 20+len(P)*590), "#e9e7ee"); dr = ImageDraw.Draw(page)
for r, (k, name, cols, note) in enumerate(P):
    cp.CAT[:4] = cols
    y = 20+r*590
    for c_, (tag, fig) in enumerate((("lines", cp.line_plot(f"{k} {name}", n=4, series_dash=STY)),
                                     ("bars", cp.grouped_bars(f"{k} {name}", n=4)))):
        svg = out/f"{k}-{tag}.svg"; svg.write_text(fig.svg())
        subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
        page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (20+c_*660, y))
    for j, c in enumerate(cols):
        dr.rounded_rectangle((20+j*170, y+472, 60+j*170, y+512), 8, fill=c)
        dr.text((68+j*170, y+480), c, font=f2, fill="#333")
    dr.text((700, y+472), f"{k}: {name}", font=F, fill="#222"); dr.text((700, y+510), note, font=f2, fill="#555")
page.save(out/"preview-palettes.png")
