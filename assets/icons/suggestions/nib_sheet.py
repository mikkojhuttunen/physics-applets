"""Compare calligraphic pen angles: python3 nib_sheet.py outdir"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import make_icons as m
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
ANGLES = (0, 13, 32, 45, 50, 63, 76)
ICONS = ("lens", "laser", "tetrahedron", "potential", "levels", "town", "blocks", "coin")
px, gap = 150, 14
page = Image.new("RGB", (130+len(ICONS)*(px+gap), 120+len(ANGLES)*(px+gap)), "#e9e7ee")
dr = ImageDraw.Draw(page)
dr.text((20,24), "Calligraphic pen angle", font=F(40), fill="#222")
for r, ang in enumerate(ANGLES):
    m.NIB = ang
    y = 100+r*(px+gap)
    dr.text((20, y+px//2), f"{ang}°", font=F(34), fill="#222", anchor="lm")
    for c, name in enumerate(ICONS):
        svg = out/f"{name}-nib{ang:02d}.svg"
        svg.write_text(m.render(name, "calligraphic"))
        png = svg.with_suffix(".png")
        subprocess.run(["rsvg-convert","-w","512","-h","512",str(svg),"-o",str(png)], check=True)
        im = Image.open(png).convert("RGBA").resize((px,px), Image.LANCZOS)
        mk = Image.new("L",(px*4,px*4),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,px*4-1,px*4-1), px*.88, fill=255)
        im.putalpha(mk.resize((px,px), Image.LANCZOS))
        page.paste(im, (110+c*(px+gap), y), im)
        # pen-tip marker
    x0, y0 = 72, y+px-14
    import math
    a = math.radians(ang); dx, dy = 16*math.cos(a), -16*math.sin(a)
    dr.line((x0-dx, y0-dy, x0+dx, y0+dy), fill="#26222e", width=6)
page.save(out/"preview-nib-angles.png")
