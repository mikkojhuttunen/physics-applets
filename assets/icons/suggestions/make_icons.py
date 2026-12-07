#!/usr/bin/env python3
"""App icon suggestions: Physics Applets and Matikkapuri in cartoon, pencil and crayon styles.
Usage: python3 make_icons.py [outdir]   (needs rsvg-convert for the PNGs)
Shapes are given once; each style renders them differently. Vector only, seeded."""
import math, random, subprocess, sys, zlib
from pathlib import Path

S = 512
INK = "#26222e"

def circle(cx, cy, r, n=40):
    return [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def ellipse(cx, cy, rx, ry, rot=0, n=64):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx+rx*math.cos(t)*c-ry*math.sin(t)*s, cy+rx*math.cos(t)*s+ry*math.sin(t)*c)
            for t in (2*math.pi*i/n for i in range(n))]
def rect(x, y, w, h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def P(pts, fill, edge=True): return ("poly", pts, fill, edge)
def L(pts, color, w): return ("line", pts, color, w)

# ---------- concepts: (background colour, items) ----------
def lens():
    arc = [(256+62*math.sin(math.pi*i/24), 96+320*i/24) for i in range(25)]
    body = arc + [(512-x, y) for x, y in arc[::-1]][1:-1]
    rays = [L([(54,y),(256,y),(420,256),(462,256+(256-y)*42/164)], c, 17)
            for y, c in ((170,"#ff5a4e"),(256,"#ffc93c"),(342,"#ff5a4e"))]
    return "#28336e", [P(body, "#8fd6ee")] + rays + [P(circle(420,256,20), "#ffe066")]

def laser():
    def mirror(x, sgn):   # concave face towards the cavity
        face = [(x+sgn*(20*(i/12-1)**2), 146+220*i/24) for i in range(25)]
        return P(face + [(x-sgn*34, 366), (x-sgn*34, 146)], "#9fd8ea")
    def wave(sign):
        return [(x, 256+sign*62*math.sin(math.pi*(x-118)/92)) for x in range(118, 395, 6)]
    return "#3a2a5c", [
        L(wave(1), "#ff5a4e", 17), L(wave(-1), "#ff5a4e", 17),
        mirror(104, 1), mirror(408, -1),
        L([(444,256),(476,256)], "#ff5a4e", 24),
        P(rect(60,388,392,34), "#c9c3d3")]

def atom():
    items = []
    for k in range(3):
        e = ellipse(256,256,184,68,k*math.pi/3+math.pi/2)
        items.append(L(e+[e[0]], "#ffffff", 14))
    items.append(P(circle(256,256,48), "#ff7a45"))
    for x, y in ((256,72),(415,348),(97,348)):
        items.append(P(circle(x,y,25), "#ffd23f"))
    return "#14797a", items

def town():
    return "#8fd0f4", [
        P(circle(396,118,44), "#ffd23f"),
        P(rect(36,390,440,74), "#6bb85a"),
        P(rect(96,170,110,230), "#c9c3d3"),
        P([(80,178),(151,72),(222,178)], "#d9483b"),
        P(rect(206,262,214,138), "#ffe3b0"),
        P([(188,272),(313,164),(438,272)], "#e8723a"),
        P([(130,400),(130,350),(151,328),(172,350),(172,400)], "#8a5a3b"),
        P(circle(151,238,27), "#fff6d6"),
        L([(151,222),(151,254)], INK, 10), L([(135,238),(167,238)], INK, 10),
        P(rect(272,290,82,82), "#5aa9e6"),
        L([(313,304),(313,358)], "#ffffff", 16), L([(286,331),(340,331)], "#ffffff", 16)]

def blocks():
    def block(x, y, col): return P(rect(x,y,160,160), col)
    return "#fff0c9", [
        block(86,262,"#e8584a"), block(266,262,"#3f8fd8"), block(176,92,"#58b368"),
        L([(256,128),(256,216)], "#ffffff", 28), L([(212,172),(300,172)], "#ffffff", 28),
        L([(124,320),(208,320)], "#ffffff", 28), L([(124,364),(208,364)], "#ffffff", 28),
        L([(310,306),(382,378)], "#ffffff", 28), L([(382,306),(310,378)], "#ffffff", 28)]

def picoin():
    pi = [(150,184),(176,164),(374,164),(374,208),(334,208),(334,310),(342,330),(364,320),
          (374,342),(344,366),(302,360),(288,330),(288,208),(232,208),(222,300),(194,362),
          (150,348),(176,296),(184,208),(168,214)]
    return "#6a4bbf", [P(circle(256,256,184), "#f2a81d"), P(circle(256,256,150), "#ffd75a"),
                       P(pi, "#6a2f2a")]

# ---------- solid state: conventional diamond / zinc blende cell ----------
def project(x, y, z, scale=262, yaw=math.radians(31), tilt=math.radians(10)):
    x, y, z = x-.5, y-.5, z-.5
    x, z = x*math.cos(yaw)+z*math.sin(yaw), -x*math.sin(yaw)+z*math.cos(yaw)
    y, z = y*math.cos(tilt)-z*math.sin(tilt), y*math.sin(tilt)+z*math.cos(tilt)
    return (256+x*scale, 256-y*scale), z          # larger z = nearer the viewer

INNER = [(.25,.25,.25), (.75,.75,.25), (.75,.25,.75), (.25,.75,.75)]
FCC = [(x,y,z) for x in (0,.5,1) for y in (0,.5,1) for z in (0,.5,1)
       if (x==.5)+(y==.5)+(z==.5) in (0,2)]

def cell(col_fcc, col_inner, bg):
    drawn = []                                    # (depth, item)
    corners = [(x,y,z) for x in (0,1) for y in (0,1) for z in (0,1)]
    for i, a in enumerate(corners):
        for b in corners[i+1:]:
            if sum(u != v for u, v in zip(a,b)) == 1:
                (p,za), (q,zb) = project(*a), project(*b)
                drawn.append(((za+zb)/2-.2, L([p,q], "#8f9bb8", 5)))
    for a in INNER:
        near = [b for b in FCC if abs(math.dist(a,b)-math.sqrt(3)/4) < 1e-6]
        assert len(near) == 4
        for b in near:
            (p,za), (q,zb) = project(*a), project(*b)
            drawn.append(((za+zb)/2, L([p,q], "#ffffff", 9)))
    for pts, col, r in ((FCC, col_fcc, 21), (INNER, col_inner, 23)):
        for a in pts:
            p, z = project(*a)
            drawn.append((z+.01, P(circle(*p, r*(1+.18*z), 24), col)))
    return bg, [it for _, it in sorted(drawn, key=lambda t: t[0])]

def diamond(): return cell("#5fd0e8", "#5fd0e8", "#1f2f4a")
def zincblende(): return cell("#ffc93c", "#b574e0", "#243b3a")

def tetra():
    mid = (256,262)
    ends = [((256,82),0), ((105,350),1), ((407,350),1), ((298,420),2)]
    out = []
    for (p, layer) in ends[:3]:
        out += [L([mid,p], "#ffffff", 26), P(circle(*p, 48), "#ffc93c")]
    out.append(P(circle(*mid, 66), "#b574e0"))
    out += [L([(268,300), ends[3][0]], "#ffffff", 30), P(circle(*ends[3][0], 56), "#ffc93c")]
    return "#243b3a", out

# ---------- structure of matter ----------
def nucleus():
    red, blue = "#ef5648", "#4d9be6"
    pos = [(150,196),(206,176),(258,208),(122,252),(130,320),(266,270),(180,358),
           (240,340),(176,224),(224,250),(180,290),(228,300),(146,278),(208,204)]
    out = [P(circle(x,y,37,28), red if i%2 else blue) for i,(x,y) in enumerate(pos)]
    out += [L([(300,208),(340,174)], "#ffe066", 15), L([(318,238),(360,214)], "#ffe066", 15)]
    for (x,y), col in zip(((386,108),(430,118),(380,152),(424,162)), (red,blue,blue,red)):
        out.append(P(circle(x,y,28,24), col))
    return "#2d2a55", out

def potential():
    r0, depth = 220, 210
    def V(x): return 160 + depth*(1-(1-math.exp(-(x-r0)/76))**2)
    curve = [(x, V(x)) for x in range(150,463,6) if V(x) >= 74]
    dash = [L([(x,160),(x+22,160)], "#9fd8ea", 10) for x in range(86,440,52)]
    return "#17566b", [L([(76,70),(76,440)], "#9fd8ea", 12)] + dash + [
        L(curve, "#ffffff", 20), P(circle(r0-31, 425, 31), "#ff7a45"), P(circle(r0+31, 425, 31), "#ffd23f")]

def levels():
    ys = (404, 236, 150, 100)                     # schematic spacing, crowding upwards
    out = [L([(80,y),(300,y)], "#ffffff", 16) for y in ys]
    out += [L([(150,164),(150,376)], "#ffd23f", 14), L([(124,352),(150,386),(176,352)], "#ffd23f", 14),
            P(circle(150,150,30), "#4d9be6")]
    wave = [(x, 320+30*math.sin((x-220)/52*2*math.pi)) for x in range(220,429,4)]
    out += [L(wave, "#ff5a4e", 15), L([(414,290),(458,320),(414,350)], "#ff5a4e", 15)]
    return "#4a2147", out

ICONS = {"physics": {"lens": lens, "laser": laser, "atom": atom},
         "solid-state": {"diamond": diamond, "zincblende": zincblende, "tetrahedron": tetra},
         "structure-of-matter": {"nucleus": nucleus, "potential": potential, "levels": levels},
         "matikkapuri": {"town": town, "blocks": blocks, "coin": picoin}}

# ---------- helpers ----------
def rgb(h): return [int(h[i:i+2], 16) for i in (1,3,5)]
def mix(a, b, t): return "#%02x%02x%02x" % tuple(round(x+(y-x)*t) for x, y in zip(rgb(a), rgb(b)))
def lum(h): r, g, b = rgb(h); return (0.299*r+0.587*g+0.114*b)/255
def d(pts, close=False):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + ("Z" if close else "")
def stroke(pts, col, w, op=1.0, close=False):
    return (f'<path d="{d(pts,close)}" fill="none" stroke="{col}" stroke-width="{w:.1f}" '
            f'stroke-opacity="{op:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
def wobble(rng, pts, amp, close=False, step=22):
    if close: pts = pts + [pts[0]]
    out = []
    ph, f = rng.random()*7, rng.uniform(.02,.04); s = 0
    for (x0,y0), (x1,y1) in zip(pts, pts[1:]):
        ln = math.hypot(x1-x0, y1-y0); n = max(1, int(ln/step))
        nx, ny = ((y0-y1)/ln, (x1-x0)/ln) if ln else (0,0)
        for i in range(n):
            t = i/n; j = amp*math.sin(ph+(s+t*ln)*f) + rng.uniform(-amp,amp)*.35
            out.append((x0+(x1-x0)*t+nx*j, y0+(y1-y0)*t+ny*j))
        s += ln
    out.append(out[0] if close else pts[-1])
    return out
def hatch(rng, pts, angle, spacing, jit):
    """Parallel strokes covering the bounding circle of a polygon (clip afterwards)."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    R = math.hypot(max(xs)-min(xs), max(ys)-min(ys))/2 + 6
    c, s = math.cos(angle), math.sin(angle)
    v = -R
    while v < R:
        half = math.sqrt(max(R*R-v*v, 0))
        a, b = -half+rng.uniform(-jit,jit), half+rng.uniform(-jit,jit)
        yield [(cx+c*u-s*w, cy+s*u+c*w) for u, w in
               ((a, v+rng.uniform(-jit,jit)/3), ((a+b)/2, v+rng.uniform(-jit,jit)/2),
                (b, v+rng.uniform(-jit,jit)/3))], (cx+s*-v, cy+c*v)
        v += spacing*rng.uniform(.8,1.2)

# ---------- calligraphic helpers ----------
import colorsys
NIB = 40   # pen angle in degrees, rising to the right

def vivid(h, bg=False):
    r, g, b = (c/255 for c in rgb(h))
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    if ss < .15: return h                               # keep whites and greys
    ss = max(ss, .55 if bg else .82); vv = vv if bg else max(vv, .82)
    return "#%02x%02x%02x" % tuple(round(c*255) for c in colorsys.hsv_to_rgb(hh, ss, vv))

def nib(pts, w, col, op=1.0, close=False, minw=2.2, taper=True, angle=None):
    """Broad-nib stroke: the nib (a segment of length w at NIB degrees) swept along the path.
    Width follows the stroke direction; open strokes taper a little at the ends."""
    a = math.radians(NIB if angle is None else angle); ux, uy = math.cos(a)/2, -math.sin(a)/2
    n = len(pts); left, right = [], []
    for i, (x, y) in enumerate(pts):
        t = i/(n-1) if n > 1 else .5
        k = 1 if close or not taper else .5+.5*min(1, t/.15, (1-t)/.15)
        left.append((x+ux*w*k, y+uy*w*k)); right.append((x-ux*w*k, y-uy*w*k))
    body = d(left) + " L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in right[::-1]) + "Z"
    if close: body = d(left, True) + " " + d(right[::-1], True)
    return (f'<path d="{body}" fill="{col}" fill-opacity="{op:.2f}" fill-rule="nonzero"/>'
            + stroke(pts, col, max(minw, .34*w), op, close))

# ---------- styles ----------
def shrink(item, k):
    pts = [(256+(x-256)*k, 256+(y-256)*k) for x, y in item[1]]
    return (item[0], pts, item[2], item[3] if item[0] == "poly" else item[3]*k)

def render(name, style, k=1.0):
    bg, items = ICONS_FLAT[name]()
    items = [shrink(it, k) for it in items]
    rng = random.Random(zlib.crc32(f"{name}-{style}".encode()))
    o = {"diamond": .55, "zincblende": .55, "nucleus": .7}.get(name, 1.0)
    accent = name in ("diamond","zincblende","tetrahedron","nucleus","potential","levels")
    defs, out = [], []
    def clip(pts):
        i = f"c{len(defs)}"
        defs.append(f'<clipPath id="{i}"><path d="{d(pts,True)}"/></clipPath>')
        return f'<g clip-path="url(#{i})">'

    if style == "calligraphic":
        bgv = vivid(bg, True)
        out.append(f'<rect width="{S}" height="{S}" fill="{bgv}"/>')
        out.append(f'<circle cx="256" cy="236" r="212" fill="{mix(bgv,"#ffffff",.13)}"/>')
        for _ in range(3):   # loose pen swashes in the background
            y0 = rng.uniform(60, 470)
            sw = [(x, y0+14*math.sin(x/70+rng.random()*6)) for x in range(int(rng.uniform(10,120)), int(rng.uniform(140,300)), 8)]
            out.append(nib(sw, 10, "#ffffff", .10))
        for it in items:
            if it[0] == "poly":
                _, pts, fill, edge = it
                f = vivid(fill)
                out.append(f'<path d="{d(wobble(rng,pts,1.2*o,True,10),True)}" fill="{f}"/>')
                if not edge: continue
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                w, h = max(xs)-min(xs)+1, max(ys)-min(ys)+1
                out.append(clip(pts))   # pencil nod: pen hatching on the shadow side
                for ln, (mx, my) in hatch(rng, pts, .95, 9, 5):
                    if ((mx-min(xs))/w + (my-min(ys))/h)/2 > .55:
                        out.append(nib(ln, 6*o, INK, .30))
                out.append("</g>")
                if w > 40 and h > 40:   # highlight tick
                    cx, cy = min(xs)+w*.3, min(ys)+h*.28
                    out.append(nib([(cx-w*.06, cy+h*.05), (cx, cy-h*.02), (cx+w*.08, cy-h*.04)], 9*o, "#ffffff", .8))
                out.append(nib(wobble(rng,pts,2.2*o,True,10), 17*o, INK, close=True))
            else:
                _, pts, col, w = it
                c = vivid(col)
                path = wobble(rng, pts, 1.8, step=10)
                if col != INK: out.append(nib(path, w+16*o, INK))
                out.append(nib(path, w*1.15, c))

    elif style == "cartoon":
        out.append(f'<rect width="{S}" height="{S}" fill="{bg}"/>')
        out.append(f'<circle cx="256" cy="236" r="212" fill="{mix(bg,"#ffffff",.12)}"/>')
        for it in items:
            if it[0] == "poly":
                _, pts, fill, edge = it
                out.append(f'<path d="{d(pts,True)}" fill="{fill}"/>')
                if edge:   # shade on the lower right, glint on the upper left
                    out.append(clip(pts))
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    w, h = max(xs)-min(xs), max(ys)-min(ys)
                    shade = [(x-w*.14, y-h*.14) for x, y in pts]
                    out.append(f'<path d="{d(pts,True)} {d(shade,True)}" fill-rule="evenodd" fill="{INK}" fill-opacity=".16"/>')
                    out.append(f'<ellipse cx="{min(xs)+w*.34:.0f}" cy="{min(ys)+h*.28:.0f}" rx="{w*.08:.0f}" ry="{h*.05:.0f}" fill="#fff" fill-opacity=".55"/></g>')
                    out.append(stroke(pts, INK, 11*o, close=True))
            else:
                _, pts, col, w = it
                if col != INK: out.append(stroke(pts, INK, w+11*o))
                out.append(stroke(pts, col, w))

    elif style == "pencil":
        paper, lead = "#f4f0e6", "#34343a"
        out.append(f'<rect width="{S}" height="{S}" fill="{paper}"/>')
        for _ in range(900):
            x, y = rng.uniform(0,S), rng.uniform(0,S)
            out.append(stroke([(x,y),(x+rng.uniform(2,7), y-rng.uniform(1,4))], lead, .8, .10))
        for it in items:
            if it[0] == "poly":
                _, pts, fill, edge = it
                dark = 1-lum(fill)
                out.append(f'<path d="{d(pts,True)}" fill="{mix(paper,lead,dark*.18)}"/>')
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                out.append(clip(pts))
                for ang, thr, sp in ((-.8, 0, 11-6*dark), (.65, .42, 12)):
                    if dark < thr: continue
                    for ln, (mx,my) in hatch(rng, pts, ang, sp, 7):
                        t = ((mx-min(xs))/(max(xs)-min(xs)+1)+(my-min(ys))/(max(ys)-min(ys)+1))/2
                        out.append(stroke(ln, lead, rng.uniform(1.6,2.8), min(.85, .18+.55*max(0,min(1,t))+.2*dark)))
                if accent:     # light coloured pencil over the graphite
                    for ln, _ in hatch(rng, pts, -.25, 7, 4):
                        out.append(stroke(ln, fill, 4, .7))
                out.append("</g>")
                out.append(stroke(wobble(rng,pts,2.0*o,True), lead, 8*o, .92))
                out.append(stroke(wobble(rng,pts,3.5*o,True), lead, 3*o, .6))
            else:
                _, pts, col, w = it   # white and ink lines in graphite, coloured rays in coloured pencil
                if col in ("#ffffff", INK):
                    over_dark = col == "#ffffff" and name in ("blocks","town")
                    if over_dark:   # eraser stroke with a graphite edge
                        out.append(stroke(wobble(rng,pts,1.5), lead, w+8, .85))
                        out.append(stroke(wobble(rng,pts,1.0), paper, w, 1))
                    else:
                        for k in range(3): out.append(stroke(wobble(rng,pts,2.4), lead, w*.5, .72))
                else:
                    for k in range(5): out.append(stroke(wobble(rng,pts,3.2), mix(col,lead,.12), w*.34, .72))

    else:  # crayon
        paper = "#fffdf6"
        def scribble(pts, col, sp, width, angle):
            for pas, (da, op) in enumerate(((0,.85),(.5,.55))):
                for ln, _ in hatch(rng, pts, angle+da, sp*(1+pas*.6), 14):
                    out.append(stroke(wobble(rng,ln,2.5,step=40), mix(col,rng.choice(("#ffffff",INK)),rng.uniform(0,.1)),
                                      width*rng.uniform(.75,1.15), op))
        def grain(pts, n):
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            for _ in range(n):
                x, y = rng.uniform(min(xs),max(xs)), rng.uniform(min(ys),max(ys))
                out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(.6,1.6):.1f}" fill="{paper}" fill-opacity=".45"/>')
        full = rect(0,0,S,S)
        out.append(f'<rect width="{S}" height="{S}" fill="{mix(bg,paper,.35)}"/>')
        scribble(full, bg, 17, 17, -.6); grain(full, 700)
        for it in items:
            if it[0] == "poly":
                _, pts, fill, edge = it
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                area = (max(xs)-min(xs))*(max(ys)-min(ys))
                out.append(f'<path d="{d(pts,True)}" fill="{mix(fill,paper,.4)}"/>')
                out.append(clip(pts)); scribble(pts, fill, 11, 12, rng.uniform(-1.1,-.5)); grain(pts, int(area/320)); out.append("</g>")
                if edge:
                    c = mix(fill, INK, .6)
                    out.append(stroke(wobble(rng,pts,2.8,True), c, 10*o, .92))
                    out.append(stroke(wobble(rng,pts,4.5,True), c, 4*o, .6))
            else:
                _, pts, col, w = it
                if col != INK: out.append(stroke(wobble(rng,pts,2.5), mix(col,INK,.6), w+9*o, .75))
                for k in range(3): out.append(stroke(wobble(rng,pts,2.2), col, w*.7, .85))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
            f'<defs>{"".join(defs)}</defs>{"".join(out)}</svg>')

ICONS_FLAT = {k: f for app in ICONS.values() for k, f in app.items()}
STYLES = ("cartoon", "pencil", "crayon", "calligraphic")

if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    if len(sys.argv) > 2: NIB = float(sys.argv[2])   # calligraphic pen angle, degrees
    for app, concepts in ICONS.items():
        for concept in concepts:
            for style in STYLES:
                folder = root/app/f"{concept}-{style}"
                folder.mkdir(parents=True, exist_ok=True)
                svg = folder/"icon.svg"
                svg.write_text(render(concept, style))
                for fn, px in (("icon-512.png",512),("icon-192.png",192),("apple-touch-icon.png",180),("favicon-32.png",32)):
                    subprocess.run(["rsvg-convert","-w",str(px),"-h",str(px),str(svg),"-o",str(folder/fn)], check=True)
                # Android maskable: artwork shrunk into the central safe circle
                subprocess.run(["rsvg-convert","-o",str(folder/"icon-maskable-512.png")],
                               input=render(concept, style, .78).encode(), check=True)
