"""Dot shapes for dotted calligraphic lines: python3 dot_sheet.py outdir"""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import calli_plots as cp
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 28)
V = [("D1", "round", "round"),
     ("D2", "ellipse along the line, 1.3 : 1", "ellipse-1.3"),
     ("D3", "ellipse along the line, 1.6 : 1", "ellipse-1.6"),
     ("D4", "pen dab, flat (0°), 1.5 : 1", "dab-0"),
     ("D5", "pen dab, tilted 45°, 1.5 : 1", "dab-45"),
     ("D6", "calligraphic tick (current)", "nib")]
def zoom(dot):   # one big dotted wave, drawn at 3x
    f = cp.Fig("", 7); W, H = 420, 460
    pts = [(20+x, 230+120*math.sin(x/58)) for x in range(0, 381, 3)]
    f.dataline(pts, cp.CAT[0], w=9, dot=dot, dash="dotted")
    body = "".join(f.out)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="60 110 300 240">'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="{cp.PAPER}"/>{body}</svg>')
page = Image.new("RGB", (20+640+20+460+20, 20+len(V)*520), "#e9e7ee"); dr = ImageDraw.Draw(page)
for i, (k, name, dot) in enumerate(V):
    svg = out/f"dots-{k}.svg"
    svg.write_text(cp.line_plot(f"Dotted {k}", dash="dotted", dot=dot).svg())
    subprocess.run(["rsvg-convert", "-z", "2", str(svg), "-o", str(svg.with_suffix(".png"))], check=True)
    z = out/f"dots-{k}-zoom.svg"; z.write_text(zoom(dot))
    subprocess.run(["rsvg-convert", "-w", "460", "-h", "460", str(z), "-o", str(z.with_suffix(".png"))], check=True)
    y = 20+i*520
    page.paste(Image.open(svg.with_suffix(".png")).convert("RGB").resize((640, 460), Image.LANCZOS), (20, y))
    page.paste(Image.open(z.with_suffix(".png")).convert("RGB"), (680, y))
    dr.text((20, y+468), f"{k}: {name}", font=F, fill="#222"); dr.text((680, y+468), "zoom", font=F, fill="#666")
page.save(out/"preview-dots.png")
