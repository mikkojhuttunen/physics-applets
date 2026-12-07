import sys, base64, subprocess
from pathlib import Path
root = Path(sys.argv[1]); dest = Path(sys.argv[2])
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
def icon(p, px):
    im = Image.open(p/"icon-512.png").convert("RGBA").resize((px,px), Image.LANCZOS)
    m = Image.new("L",(px*4,px*4),0); ImageDraw.Draw(m).rounded_rectangle((0,0,px*4-1,px*4-1), px*4*.22, fill=255)
    im.putalpha(m.resize((px,px), Image.LANCZOS)); return im
SETS = (("physics","Physics Applets",("lens","laser","atom"),"ABC"),
        ("solid-state","Solid state (FYS310)",("diamond","zincblende","tetrahedron"),"DEF"),
        ("structure-of-matter","Structure of matter (FYS232)",("nucleus","potential","levels"),"GHI"),
        ("matikkapuri","Matikkapuri",("town","blocks","coin"),"ABC"))
for app, title, cs, letters in SETS:
    W, H = 1430, 1240
    page = Image.new("RGB",(W,H),"#e9e7ee"); dr = ImageDraw.Draw(page)
    dr.text((40,30), title, font=F(48), fill="#222")
    for j, st in enumerate(("cartoon","pencil","crayon","calligraphic")):
        dr.text((40+j*350+150,110), st, font=F(32), fill="#222", anchor="ma")
        for i, c in enumerate(cs):
            im = icon(root/app/f"{c}-{st}", 300); page.paste(im,(40+j*350,170+i*350),im)
            dr.text((40+j*350+150, 170+i*350+308), f"{letters[i]}{j+1}  {c}", font=F(26), fill="#333", anchor="ma")
    page.save(dest/f"preview-{app}.png")
# home-screen size check
page = Image.new("RGB",(12*84+20, 4*84+20), "#23252e")
for r,(app,_,cs,_l) in enumerate(SETS):
    for k,(c,st) in enumerate((c,s) for c in cs for s in ("cartoon","pencil","crayon","calligraphic")):
        im = icon(root/app/f"{c}-{st}", 64); page.paste(im,(20+k*84,20+r*84),im)
page.save(dest/"preview-small.png")

# calligraphic set on its own
page = Image.new("RGB",(4*270+40, 4*300+120),"#e9e7ee"); dr = ImageDraw.Draw(page)
dr.text((30,30), "Calligraphic style (nib 40 deg)", font=F(44), fill="#222")
for r,(app,title,cs,letters) in enumerate(SETS):
    dr.text((30,110+r*300), title, font=F(24), fill="#333")
    for k,c in enumerate(cs):
        im = icon(root/app/f"{c}-calligraphic", 230); page.paste(im,(30+k*270,145+r*300),im)
page.save(dest/"preview-calligraphic.png")
