#!/usr/bin/env python3
"""Example plots in the calligraphic style (broad nib, hand wobble, vivid colours).
Usage: python3 calli_plots.py [outdir] [line_angle=0] [axes_angle=45]   (PNG needs rsvg-convert)
All data are random (seeded) and every figure says so."""
import math, random, subprocess, sys
from pathlib import Path
import numpy as np
import make_icons as m
from make_icons import wobble, hatch, mix, stroke, d

PLOT_NIB = 45   # pen angle for axes, ticks, bar and marker outlines (degrees)
LINE_NIB = 0    # pen angle for data lines

def nib(*a, **k):
    k.setdefault("angle", PLOT_NIB)
    return m.nib(*a, **k)

W, H = 640, 460
X0, X1, Y0, Y1 = 92, 604, 70, 386          # plot area (Y0 top)
PAPER, INK, INK2 = "#fffbf2", "#26222e", "#5b5666"
# categorical order: palette P4 "Material" (user's choice), blue, red, purple, green, amber.
# Validated on PAPER with the dataviz validator: every pair passes except red/green
# (deutan ΔE 7.0), so the red/green rule below is enforced.
CAT = ["#3d8ef5", "#d62020", "#9c27b0", "#2e7d32", "#c47f00"]
RED, GREEN = CAT[1], CAT[3]

# ---- red/green rule (colour-blind readers) ----
# Red and green may never be told apart by colour alone:
#  * lines: red and green series must use different line styles (auto-fixed in line_plot,
#    checked for every data line when the SVG is written);
#  * bars (Fig.box): green fills get cross-hatching, other fills single hatching;
#  * markers: red and green series use different marker shapes.
ALT_STYLES = ["dashed", "dotted", "dashdot", "longdash"]

def cvd_styles(cols, dashes=None):
    """Return line styles where every green series differs from every red series."""
    dashes = [d_ or "solid" for d_ in (dashes or ["solid"]*len(cols))]
    reds = {dashes[i] for i, c in enumerate(cols) if c == RED}
    for j, c in enumerate(cols):
        if c == GREEN and dashes[j] in reds:
            used = set(dashes)
            dashes[j] = next((a for a in ALT_STYLES if a not in used), next(a for a in ALT_STYLES if a not in reds))
    return dashes

class RedGreenError(ValueError):
    pass

SEQ = ["#eaf1fd", "#c4d8f8", "#8fb5ef", "#5a8fe2", "#2c66cf", "#1846a0", "#0f2c6c"]   # one hue
DIV = ("#1f63d1", "#bdb8c4", "#e07000")                                                # pole, grey mid, pole
AXIS_WOB, GRID_WOB = 0.45, 0.5   # hand wobble of axes and gridlines (px)
FONT = "font-family=\"Comic Relief, Comic Sans MS, sans-serif\""

# data-line looks: pen "nib" (calligraphic) or "round" (even width), ink edge or not, hand wobble
LINE = {"pen": "nib", "w": 9, "edge": 0, "wob": 0.8, "dash": None, "angle": None, "dot": "dab-0", "dotsize": 0.65}
BASE_W = 9   # dash, gap and dot sizes are tuned at this width and scale with w   # angle None = LINE_NIB
# dot shapes for dotted lines: "round", "nib" (short calligraphic tick), or an ellipse
# ("along", aspect) long axis along the line, ("tilt", aspect, degrees) long axis fixed like a pen dab.
DOTS = {"round": "round", "nib": "nib", "ellipse-1.3": ("along", 1.3), "ellipse-1.6": ("along", 1.6),
        "dab-0": ("tilt", 1.5, 0), "dab-45": ("tilt", 1.5, 45)}
# dash patterns: list of (on, off) in px; on = 0 draws a dot. Lengths get ±15 % hand jitter.
DASHES = {"solid": None, "dashed": [(20, 11)], "dotted": [(0, 19)], "dashdot": [(22, 10), (0, 10)],
          "longdash": [(34, 12)]}

def split_dashes(pts, pattern, rng, jitter=.15):
    """Cut a polyline into (kind, points) pieces following the pattern."""
    seg = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg.append(((x0, y0), (x1, y1), math.hypot(x1-x0, y1-y0)))
    total = sum(s_[2] for s_ in seg)
    def at(t):                                 # point at arc length t
        for a, b, L in seg:
            if t <= L or (a, b, L) == seg[-1]:
                u = 0 if L == 0 else min(1, t/L)
                return (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)
            t -= L
    pieces, t, k = [], rng.uniform(0, 6), 0
    while t < total:
        on, off = pattern[k % len(pattern)]; k += 1
        j = lambda v: v*(1+rng.uniform(-jitter, jitter))
        if on == 0:
            pieces.append(("dot", [at(t), at(min(total, t+2)) if t+2 <= total else at(max(0, t-2))])); t += j(off)
        else:
            e = min(total, t+j(on)); n = max(2, int((e-t)/4))
            pieces.append(("dash", [at(t+(e-t)*i/(n-1)) for i in range(n)])); t = e + j(off)
    return pieces

class Fig:
    def dataline(self, pts, col, op=1.0, legend=False, **kw):
        o = dict(LINE, **kw)
        if not legend:
            self.lines.append((col, o["dash"] or "solid"))
        ang = LINE_NIB if o["angle"] is None else o["angle"]
        p = wobble(self.rng, pts, o["wob"], step=8) if o["wob"] else pts
        pat = DASHES.get(o["dash"], o["dash"]) if isinstance(o["dash"], str) else o["dash"]
        if pat:
            k_ = o["w"]/BASE_W   # locked proportions: thicker line -> longer dashes, bigger dots
            for kind, q in split_dashes(p, [(a*k_, b*k_) for a, b in pat], self.rng):
                if kind == "dot":
                    x, y = q[0]; r = o["w"]*.62*o["dotsize"]
                    shape = DOTS.get(o["dot"], o["dot"]) if o["pen"] == "nib" else "round"
                    if isinstance(shape, tuple):   # ellipse of the same area as the round dot
                        a = shape[1]; rx, ry = r*math.sqrt(a), r/math.sqrt(a)
                        if shape[0] == "along":
                            (x2, y2) = q[1]; rot = math.degrees(math.atan2(y2-y, x2-x))
                        else:
                            rot = -shape[2]
                        rot += self.rng.uniform(-6, 6)
                        self.out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                                        f'transform="rotate({rot:.1f} {x:.1f} {y:.1f})" fill="{col}" fill-opacity="{op}"/>')
                    elif shape == "nib":   # short calligraphic tick
                        self.out.append(nib([(x-r*.3, y+r*.12), (x+r*.3, y-r*.12)], o["w"]*1.3, col, op, taper=False, angle=ang))
                    else:
                        self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" fill-opacity="{op}"/>')
                else:
                    self.dataline(q, col, op, legend=True, **dict(o, dash=None, wob=0))   # piece of a recorded line
            return
        if o["pen"] == "nib":
            if o["edge"]: self.out.append(nib(p, o["w"]+o["edge"], INK, op, angle=ang))
            self.out.append(nib(p, o["w"], col, op, angle=ang))
        else:
            if o["edge"]: self.out.append(stroke(p, INK, o["w"]+o["edge"], op))
            self.out.append(f'<path d="{d(p)}" fill="none" stroke="{col}" stroke-width="{o["w"]}" stroke-opacity="{op}" '
                            'stroke-linecap="round" stroke-linejoin="round"/>')
    def __init__(self, title, seed):
        self.rng = random.Random(seed); self.np = np.random.default_rng(seed)
        self.out, self.defs, self.title, self.style, self.lines = [], [], title, {}, []
    def text(self, x, y, s, size=15, col=INK2, anchor="middle", bold=False, rot=0):
        tr = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot else ""
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" fill="{col}" '
                        f'text-anchor="{anchor}" font-weight="{700 if bold else 400}"{tr}>{s}</text>')
    def pen(self, pts, w, col, op=1, ink=0, close=False, amp=1.3):
        p = wobble(self.rng, pts, amp, close, step=8)
        if ink: self.out.append(nib(p, w+ink, INK, op, close))
        self.out.append(nib(p, w, col, op, close))
    def box(self, x, y, w, h, fill, hatch_it=True):
        cross = fill == GREEN                     # red/green rule: green bars cross-hatched
        pts = [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
        self.out.append(f'<path d="{d(wobble(self.rng, pts, .8, True, 8), True)}" fill="{fill}"/>')
        if hatch_it and w > 6 and h > 6:
            cid = f"c{len(self.defs)}"
            self.defs.append(f'<clipPath id="{cid}"><path d="{d(pts, True)}"/></clipPath>')
            self.out.append(f'<g clip-path="url(#{cid})">')
            for ln, (mx, my) in hatch(self.rng, pts, .95, 8, 3):
                if (mx-x)/w > .5 or cross: self.out.append(nib(ln, 4, INK, .22 if not cross else .3))
            if cross:
                for ln, _ in hatch(self.rng, pts, -.95, 9, 3): self.out.append(nib(ln, 4, INK, .3))
            self.out.append("</g>")
        self.out.append(nib(wobble(self.rng, pts, 1.0, True, 8), 5, INK, close=True))
    def axes(self, xr, yr, xt, yt, xl, yl, grid=True, fmt="{:g}", x1=X1):
        self.sx = lambda v: X0 + (v-xr[0])/(xr[1]-xr[0])*(x1-X0)
        self.sy = lambda v: Y1 - (v-yr[0])/(yr[1]-yr[0])*(Y1-Y0)
        for v in yt:
            y = self.sy(v)
            if grid: self.out.append(stroke(wobble(self.rng, [(X0, y), (x1, y)], GRID_WOB, step=18), INK2, 1.3, .28))
            self.out.append(nib([(X0-9, y), (X0, y)], 5, INK, taper=False))
            self.text(X0-14, y+5, fmt.format(v), anchor="end")
        for v in xt:
            x = self.sx(v)
            self.out.append(nib([(x, Y1), (x, Y1+9)], 5, INK, taper=False))
            self.text(x, Y1+28, v if isinstance(v, str) else fmt.format(v))
        self.pen([(X0, Y0-12), (X0, Y1), (x1+10, Y1)], 7, INK, amp=AXIS_WOB)
        self.text((X0+x1)/2, H-20, xl, 16, INK)
        self.text(26, (Y0+Y1)/2, yl, 16, INK, rot=-90)
    def legend(self, names, cols, kind="line", x=None, y=34, series_dash=None):
        step = 118 if len(names) <= 3 else (112 if len(names) == 4 else 98)
        x = X1 - step*len(names) + 8 if x is None else x
        kinds = kind if isinstance(kind, (list, tuple)) else [kind]*len(names)
        for i, (n, c, kd) in enumerate(zip(names, cols, kinds)):
            xx = x + step*i
            if kd == "line":
                st = dict(self.style, wob=0)
                if series_dash: st["dash"] = series_dash[i]
                if st.get("dash") and st["dash"] != "solid": self.dataline([(xx-2, y), (xx+30, y-1)], c, legend=True, **st)
                else: self.dataline([(xx, y+1), (xx+14, y-2), (xx+28, y)], c, legend=True, **st)
            else: self.box(xx, y-11, 22, 16, c, c == GREEN)
            self.text(xx+36, y+5, n, 15, INK, "start")
    def check_red_green(self):
        red = {d_ for c, d_ in self.lines if c == RED}; green = {d_ for c, d_ in self.lines if c == GREEN}
        if red & green:
            raise RedGreenError(f"{self.title}: red and green lines share style {sorted(red & green)}; "
                                "use cvd_styles() or give them different series_dash")
    def svg(self):
        self.check_red_green()
        rng = self.rng; bg = []
        for _ in range(3):   # faint pen swashes, as in the icons
            y0 = rng.uniform(40, 440)
            sw = [(x, y0+12*math.sin(x/70+rng.random()*6)) for x in range(int(rng.uniform(10, 300)), int(rng.uniform(330, 630)), 8)]
            bg.append(nib(sw, 9, "#c9b98f", .09))
        head = f'<text x="24" y="40" {FONT} font-size="22" font-weight="700" fill="{INK}">{self.title}</text>'
        tag = f'<text x="{W-16}" y="{H-12}" {FONT} font-size="12" fill="{INK2}" text-anchor="end">random data</text>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                f'<defs>{"".join(self.defs)}</defs><rect width="{W}" height="{H}" fill="{PAPER}"/>'
                + "".join(bg) + head + "".join(self.out) + tag + "</svg>")

def smooth(npr, x, amp=1.0, k=4):
    y = sum(npr.normal(0, amp/(j+1)) * np.sin((j+1)*x*.6 + npr.uniform(0, 6)) for j in range(k))
    return y

# ---------------- the plots ----------------
def line_plot(title="Line plot", series_dash=None, n=3, **style):
    f = Fig(title, 1); f.style = style; x = np.linspace(0, 10, 80)
    if n <= 3: ys = [2 + .25*i*x/3 + smooth(f.np, x, 1.4) + i*1.6 for i in range(n)]
    else:
        def wave():
            w_ = smooth(f.np, x, 1.4); return .9*w_/np.abs(w_).max()
        gap = min(2.2, 7.6/(n-1))
        ys = [1.2 + gap*i + wave() for i in range(n)]
    f.axes((0, 10), (-2, 10), range(0, 11, 2), range(-2, 11, 2), "time (s)", "signal (mV)")
    names = ["sample A", "sample B", "sample C", "sample D", "sample E"][:n]
    series_dash = cvd_styles(CAT[:n], series_dash or [f.style.get("dash")]*n)
    for i, (y, c, nm) in enumerate(zip(ys, CAT, names)):
        y = np.clip(y, -1.8, 9.8)
        st = dict(f.style, dash=series_dash[i])
        f.dataline([(f.sx(a), f.sy(b)) for a, b in zip(x, y)], c, **st)
    f.legend(names, CAT[:n], series_dash=series_dash); return f

def scatter_plot():
    f = Fig("Scatter with linear fit", 2)
    x = f.np.uniform(0.5, 9.5, 55); y = 1.2 + .72*x + f.np.normal(0, .9, x.size)
    a, b = np.polyfit(x, y, 1)
    f.axes((0, 10), (0, 10), range(0, 11, 2), range(0, 11, 2), "dose (a.u.)", "response (a.u.)")
    f.dataline([(f.sx(0.2), f.sy(b+a*0.2)), (f.sx(9.8), f.sy(b+a*9.8))], CAT[1])
    for xi, yi in zip(x, y):
        cx, cy = f.sx(xi), f.sy(yi)
        f.out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{PAPER}"/>')    # surface ring
        f.out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.2" fill="{CAT[0]}"/>')
        f.out.append(nib(m.circle(cx, cy, 6.2, 16) + [m.circle(cx, cy, 6.2, 16)[0]], 3.4, INK, close=True))
    f.legend(["measured", f"fit, slope {a:.2f}"], CAT[:2], "line", x=X1-280); return f

def grouped_bars(title="Grouped bars", n=3):
    f = Fig(title, 3); cats = ["Q1", "Q2", "Q3", "Q4"]
    vals = f.np.uniform(2, 9, (4, n))
    f.axes((0, 4), (0, 10), [], range(0, 11, 2), "quarter", "count (×100)")
    bw = 32 if n <= 3 else 25
    for i, row in enumerate(vals):
        xc = f.sx(i+.5)
        for j, v in enumerate(row):
            x = xc + (j-n/2)*(bw+2)
            f.box(x, f.sy(v), bw, f.sy(0)-f.sy(v), CAT[j])
        f.text(xc, Y1+28, cats[i])
        f.out.append(nib([(xc, Y1), (xc, Y1+9)], 5, INK, taper=False))
    f.legend([f"team {j+1}" for j in range(n)], CAT[:n], "box"); return f

def histogram():
    f = Fig("Histogram with normal curve", 4)
    s = f.np.normal(5, 1.4, 500); edges = np.linspace(0, 10, 21); n, _ = np.histogram(s, edges)
    f.axes((0, 10), (0, 90), range(0, 11, 2), range(0, 91, 15), "energy (eV)", "events")
    for k, c in enumerate(n):
        if c: f.box(f.sx(edges[k])+1, f.sy(c), f.sx(edges[k+1])-f.sx(edges[k])-2, f.sy(0)-f.sy(c), CAT[2])
    x = np.linspace(0, 10, 120); pdf = 500*.5/(1.4*math.sqrt(2*math.pi))*np.exp(-(x-5)**2/(2*1.4**2))
    f.dataline([(f.sx(a), f.sy(b)) for a, b in zip(x, pdf)], CAT[3])
    f.legend(["events", "normal fit"], [CAT[2], CAT[3]], ["box", "line"], x=X1-250); return f

def error_bars():
    f = Fig("Mean ± standard deviation", 5); x = np.arange(1, 9)
    f.axes((0, 9), (0, 12), range(1, 9), range(0, 13, 3), "temperature step", "rate (1/s)")
    names = ["sample A", "sample B"]
    for j, (c, off) in enumerate(zip(CAT[:2], (-.13, .13))):
        mu = 2 + .9*x + (j*1.5) + f.np.normal(0, .6, x.size); sd = f.np.uniform(.4, 1.3, x.size)
        f.dataline([(f.sx(a+off), f.sy(b)) for a, b in zip(x, mu)], c, op=.55, w=3.5)
        for a, b, e in zip(x+off, mu, sd):
            X = f.sx(a)
            f.out.append(nib([(X, f.sy(b-e)), (X, f.sy(b+e))], 5, INK, taper=False))
            for yy in (b-e, b+e): f.out.append(nib([(X-7, f.sy(yy)), (X+7, f.sy(yy))], 5, INK, taper=False))
            shape = m.circle(X, f.sy(b), 7.5, 16) if j == 0 else [(X, f.sy(b)-9), (X+9, f.sy(b)), (X, f.sy(b)+9), (X-9, f.sy(b))]
            f.out.append(f'<path d="{d(shape, True)}" fill="{c}"/>'); f.out.append(nib(shape+[shape[0]], 3.4, INK, close=True))
    f.legend(names, CAT[:2]); return f

def seq_color(t, binned=False):
    """Colour for t in 0..1 from the blue ramp: continuous blend, or one of the steps."""
    t = min(1, max(0, t)); n = len(SEQ)
    if binned: return SEQ[min(n-1, int(t*n))]
    u = t*(n-1); i = min(n-2, int(u))
    return mix(SEQ[i], SEQ[i+1], u-i)

# colour bar: ONE plain hand-drawn rectangle, no shading or texture (user's choice: keep it simple).
#   gradient  smooth gradient (default; continuous data)
#   bands     stepped colours, no gaps (when exact levels matter; the plot then uses the same steps)
CBAR = "gradient"

def colorbar(f, x, y0, y1, style=None, w=24, ticks=(0, .5, 1), label="value"):
    style = style or CBAR
    pts = [(x, y0), (x+w, y0), (x+w, y1), (x, y1)]
    outline = wobble(f.rng, pts, .8, True, 8)
    cid = f"c{len(f.defs)}"
    f.defs.append(f'<clipPath id="{cid}"><path d="{d(outline, True)}"/></clipPath>')
    if style == "bands":
        body = []
        n = len(SEQ); h = (y1-y0)/n
        for q, c in enumerate(SEQ):   # overlap a little so no paper shows between steps
            body.append(f'<rect x="{x-4}" y="{y1-(q+1)*h-.6:.1f}" width="{w+8}" height="{h+1.2:.1f}" fill="{c}"/>')
    else:
        gid = f"g{len(f.defs)}"
        stops = "".join(f'<stop offset="{q/(len(SEQ)-1):.3f}" stop-color="{c}"/>' for q, c in enumerate(SEQ))
        f.defs.append(f'<linearGradient id="{gid}" x1="0" y1="1" x2="0" y2="0">{stops}</linearGradient>')
        body = [f'<rect x="{x-4}" y="{y0-4}" width="{w+8}" height="{y1-y0+8}" fill="url(#{gid})"/>']
    f.out.append(f'<g clip-path="url(#{cid})">' + "".join(body) + "</g>")
    f.out.append(nib(outline, 5, INK, close=True))
    for t in ticks:
        y = y1 - t*(y1-y0)
        f.out.append(nib([(x+w, y), (x+w+7, y)], 4, INK, taper=False))
        f.text(x+w+11, y+5, f"{t:g}", 13, anchor="start")
    f.text(x+w/2, y0-12, label, 13)

def field(npr, nx, ny, noise=.05):
    xs, ys = np.meshgrid(np.linspace(-2, 2, nx), np.linspace(-1.5, 1.5, ny))
    z = np.exp(-((xs-.6)**2+ys**2)) + .7*np.exp(-((xs+1)**2+(ys-.6)**2)/.5) + npr.normal(0, noise, xs.shape)
    return (z-z.min())/(z.max()-z.min())

def heatmap(title="Heatmap", cbar=None):
    cbar = cbar or CBAR
    f = Fig(title, 6); nx, ny = 10, 7
    z = field(f.np, nx, ny)
    f.axes((0, nx), (0, ny), [], [], "position x", "position y", grid=False, x1=X1-90)
    cw, ch = (X1-90-X0)/nx, (Y1-Y0)/ny
    for i in range(ny):
        for k in range(nx):
            c = seq_color(z[i, k], binned=(cbar == "bands"))
            f.out.append(f'<path d="{d(wobble(f.rng, [(X0+k*cw+1, Y0+i*ch+1), (X0+(k+1)*cw-1, Y0+i*ch+1), (X0+(k+1)*cw-1, Y0+(i+1)*ch-1), (X0+k*cw+1, Y0+(i+1)*ch-1)], .7, True, 8), True)}" fill="{c}"/>')
    colorbar(f, X1-50, Y0+14, Y1, cbar, label="counts")
    return f

def colorplot(title="Colour plot", cbar=None):
    """Smooth 2D field drawn as one picture inside a hand-drawn frame."""
    cbar = cbar or CBAR
    f = Fig(title, 6); nx, ny = 120, 76
    z = field(f.np, nx, ny, noise=.0)
    x1 = X1-90
    f.axes((-2, 2), (-1.5, 1.5), [-2, -1, 0, 1, 2], [-1.5, 0, 1.5], "x (mm)", "y (mm)", grid=False, x1=x1)
    cw, ch = (x1-X0)/nx, (Y1-Y0)/ny
    frame = wobble(f.rng, [(X0, Y0), (x1, Y0), (x1, Y1), (X0, Y1)], .6, True, 8)
    cid = f"c{len(f.defs)}"
    f.defs.append(f'<clipPath id="{cid}"><path d="{d(frame, True)}"/></clipPath>')
    cells = [f'<rect x="{X0+k*cw:.1f}" y="{Y1-(i+1)*ch:.1f}" width="{cw+.6:.1f}" height="{ch+.6:.1f}" '
             f'fill="{seq_color(z[i, k], binned=(cbar == "bands"))}"/>' for i in range(ny) for k in range(nx)]
    f.out.append(f'<g clip-path="url(#{cid})">' + "".join(cells) + "</g>")
    f.out.append(nib(frame, 4, INK, close=True))
    colorbar(f, X1-50, Y0+14, Y1, cbar, label="intensity")
    return f

def diverging_bars():
    f = Fig("Change from last year", 7)
    names = ["optics", "lasers", "solid state", "nuclear", "thermo", "quantum", "waves"]
    v = f.np.normal(0, 9, len(names)).round() + 0.0
    f.sx = lambda t: 300 + t*12
    for t in range(-20, 21, 10):
        x = f.sx(t)
        f.out.append(stroke(wobble(f.rng, [(x, Y0-4), (x, Y1)], GRID_WOB, step=18), INK2, 1.3, .28))
        f.text(x, Y1+26, f"{t:+d}" if t else "0")
    bh = (Y1-Y0)/len(names)
    for i, (n, val) in enumerate(zip(names, v)):
        y = Y0 + i*bh + 6
        c = DIV[2] if val > 0 else DIV[0]
        x0, x1 = sorted((f.sx(0), f.sx(val)))
        if val: f.box(x0, y, x1-x0, bh-12, c)
        right = val < 0                                   # name on the side away from the bar
        f.text(f.sx(0)+(12 if right else -12), y+bh/2+5, n, 15, INK, "start" if right else "end")
        lab = "0 %" if val == 0 else f"{val:+.0f} %"
        f.text(x1+8 if not right else x0-8, y+bh/2+5, lab, 14, INK2, "end" if right else "start")
    f.pen([(f.sx(0), Y0-8), (f.sx(0), Y1+4)], 6, INK)
    f.text(300, H-20, "change (%)", 16, INK)
    f.legend(["decrease", "increase"], [DIV[0], DIV[2]], "box", x=X1-236); return f

def stacked_area():
    f = Fig("Stacked area", 8); x = np.linspace(0, 12, 60)
    layers = [np.clip(2 + smooth(f.np, x, .8) + .15*i*x, .3, None) for i in range(3)]
    f.axes((0, 12), (0, 15), range(0, 13, 2), range(0, 16, 3), "month", "power use (kW)")
    base = np.zeros_like(x)
    for c, L in zip(CAT[:3], layers):
        top = base + L
        poly = [(f.sx(a), f.sy(b)) for a, b in zip(x, top)] + [(f.sx(a), f.sy(b)) for a, b in zip(x[::-1], base[::-1])]
        f.out.append(f'<path d="{d(poly, True)}" fill="{c}" fill-opacity=".9"/>')
        f.out.append(nib([(f.sx(a), f.sy(b)) for a, b in zip(x, top)], 4, PAPER, taper=False))   # surface gap
        f.pen([(f.sx(a), f.sy(b)) for a, b in zip(x, top)], 4, INK, op=.85)
        base = top
    f.legend(["heating", "lighting", "devices"], CAT[:3], "box"); return f

PLOTS = {"line": line_plot, "scatter": scatter_plot, "bars": grouped_bars, "histogram": histogram,
         "errorbars": error_bars, "heatmap": heatmap, "colorplot": colorplot, "diverging": diverging_bars, "area": stacked_area}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "plots"); out.mkdir(exist_ok=True)
    if len(sys.argv) > 2: LINE_NIB = float(sys.argv[2])
    if len(sys.argv) > 3: PLOT_NIB = float(sys.argv[3])
    for name, fn in PLOTS.items():
        p = out/f"{name}.svg"; p.write_text(fn().svg())
        subprocess.run(["rsvg-convert", "-z", "2", str(p), "-o", str(p.with_suffix(".png"))], check=True)
