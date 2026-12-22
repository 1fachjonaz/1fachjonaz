"""Hand-drawn vector scenery used across the profile: clouds, moon, blossom, figures.

Every function returns an SVG fragment. Colours are passed in so each project
card can relight the same building blocks.
"""
from __future__ import annotations

import json
import math
import random

from theme import FONTS, MOON

# ------------------------------------------------------------------ brush ---

_BRUSH: dict = {}


def brush(text: str, x: float, y: float, size: float, fill: str = MOON, opacity: float = 1,
          vertical: bool = False, gap: float = 1.0, anchor: str = "start") -> str:
    """Japanese brush lettering (Yuji Boku, OFL) drawn as outlines."""
    if not _BRUSH:
        _BRUSH.update(json.loads((FONTS / "brush-glyphs.json").read_text(encoding="utf-8")))
    step = size * gap
    if not vertical and anchor != "start":
        x -= step * len(text) * (.5 if anchor == "middle" else 1)
    out = []
    for i, ch in enumerate(text):
        _, upm, d = _BRUSH[ch]
        sc = size / upm
        px, py = (x, y + i * step) if vertical else (x + i * step, y)
        out.append(f'<path transform="translate({px:.1f} {py:.1f}) scale({sc:.4f} {-sc:.4f})" d="{d}"/>')
    return f'<g fill="{fill}" opacity="{opacity}">{"".join(out)}</g>'


# ------------------------------------------------------------------- sky ----

def radial(gid: str, color: str, inner: float, mid: float = .35, mid_op: float | None = None) -> str:
    mid_op = inner * .35 if mid_op is None else mid_op
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{inner}"/>'
            f'<stop offset="{mid}" stop-color="{color}" stop-opacity="{mid_op:.2f}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def vgrad(gid: str, *stops: tuple) -> str:
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else "") + "/>"
                for o, c, *a in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'


def milky_way(rng: random.Random, x0, y0, x1, y1, width, n=260, color="#cfd6ff") -> str:
    """Diagonal band of dust. Merged into three paths to stay light."""
    buckets: dict = {.25: [], .45: [], .8: []}
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    for _ in range(n):
        t = rng.random()
        off = rng.gauss(0, width / 2.6)
        x, y = x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off
        r = rng.choice([.5, .6, .7, .9, 1.2])
        buckets[rng.choice([.25, .25, .45, .8])].append(f"M{x - r:.1f},{y:.1f}a{r},{r} 0 1,0 {2 * r:.1f},0a{r},{r} 0 1,0 {-2 * r:.1f},0")
    return "".join(f'<path d="{"".join(p)}" fill="{color}" opacity="{o}"/>' for o, p in buckets.items() if p)


def full_moon(cx, cy, r, light="#fffaf0", shade="#e9dcc0", mare="#cdbd9a", gid="fm") -> str:
    """Large disc with soft maria. Needs no filter."""
    g = [f'<radialGradient id="{gid}" cx=".4" cy=".36" r=".75"><stop offset="0" stop-color="{light}"/>'
         f'<stop offset=".7" stop-color="{light}"/><stop offset="1" stop-color="{shade}"/></radialGradient>',
         f'<clipPath id="{gid}c"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/><filter id="{gid}b"><feGaussianBlur stdDeviation="{r * .022:.1f}"/></filter>'
         f'<g clip-path="url(#{gid}c)"><g fill="{mare}" opacity=".36" filter="url(#{gid}b)">']
    for dx, dy, rx, ry, rot, op in [(-.34, -.36, .30, .22, -20, .34), (-.02, -.50, .20, .13, 10, .28), (.26, -.30, .22, .18, 30, .30),
                                    (-.52, .02, .17, .30, 8, .26), (-.18, -.02, .22, .15, -12, .20), (.44, .02, .13, .17, 0, .24),
                                    (.10, .34, .13, .08, 20, .16), (-.30, .46, .18, .10, -8, .18), (.40, .48, .09, .06, 0, .14)]:
        x, y = cx + dx * r, cy + dy * r
        g.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx * r:.1f}" ry="{ry * r:.1f}" fill-opacity="{min(1, op * 3.2):.2f}" transform="rotate({rot} {x:.1f} {y:.1f})"/>')
    g.append("</g></g>")
    return "".join(g)


def cumulus(rng: random.Random, cx, base, w, h, dark, mid, light, lx=-.5, ly=-.7, n=26, peaks=2, at=None) -> str:
    """Cel-shaded cloud bank: stacked ranks of puffs, each rank rim-lit from (lx, ly)."""
    centers = [(rng.uniform(-.45, .45), rng.uniform(.7, 1), rng.uniform(.16, .3)) for _ in range(peaks)]
    if at:                                   # explicit peaks: [(position -1..1, height 0..1, width), ...]
        centers = at

    def env(u, k):
        e = .16 * max(0.0, 1 - abs(u) ** 3)
        for pu, ph, pw in centers:
            e = max(e, ph * math.exp(-((u - pu * (1 - .25 * k)) / pw) ** 2))
        return e * max(0.0, 1 - abs(u) ** 6)
    out = []
    for k in range(3):                       # back rank is tallest, front rank lowest
        scale = (1, .66, .36)[k]
        puffs, u = [], -1.0
        while u < 1:
            r = h * rng.uniform(.055, .15) * (1 - .12 * k)
            top = env(u, k) * h * scale * rng.uniform(.86, 1.06)
            puffs.append((cx + u * w / 2, base - top + r * .6, r))
            u += r * rng.uniform(.75, 1.25) / (w / 2)
        dense = puffs[:1]                    # close the gaps on steep flanks
        for q1 in puffs[1:]:
            q0 = dense[-1]
            steps = int(math.hypot(q1[0] - q0[0], q1[1] - q0[1]) / (.62 * (q0[2] + q1[2]) / 2))
            for i in range(1, steps):
                f = i / steps
                dense.append((q0[0] + (q1[0] - q0[0]) * f, q0[1] + (q1[1] - q0[1]) * f, (q0[2] + (q1[2] - q0[2]) * f) * rng.uniform(.8, 1.08)))
            dense.append(q1)
        puffs = dense

        def shape(ox, oy, solid=True, grow=0.0):
            d = "".join(f"M{x + ox - r - grow:.0f},{y + oy:.0f}a{r + grow:.0f},{r + grow:.0f} 0 1,0 {2 * (r + grow):.0f},0a{r + grow:.0f},{r + grow:.0f} 0 1,0 {-2 * (r + grow):.0f},0"
                        for x, y, r in puffs)
            body = f"M{puffs[0][0] + ox:.0f},{base + h * .3:.0f}" + "".join(f"L{x:.0f},{y - r * .3 + oy:.0f}" for x, y, r in puffs) + f"L{puffs[-1][0] + ox:.0f},{base + h * .3:.0f}Z"
            return d + body if solid else d
        q = h * .035
        f = .28 * k                           # front ranks sink into shadow
        out.append(f'<path d="{shape(0, 0, False)}" fill="{_mix(light, dark, f)}"/>')
        out.append(f'<path d="{shape(-lx * q, -ly * q)}" fill="{_mix(mid, dark, f)}"/>')
        out.append(f'<path d="{shape(-lx * q * 2.9, -ly * q * 2.9)}" fill="{_mix(_mix(mid, dark, .62), dark, f)}"/>')
    return "".join(out)


def poly_ridge(rng, y, amp, w, h, step=46, rough=.5) -> list:
    """Angular mountain line (cel look). Returns points."""
    a, b = rng.uniform(0, 6), rng.uniform(0, 6)
    pts = []
    x = -step
    while x < w + step:
        v = math.sin(x * .0052 + a) * .6 + math.sin(x * .013 + b) * .4 + rng.uniform(-rough, rough)
        pts.append((x, y - v * amp))
        x += step * rng.uniform(.6, 1.4)
    pts.append((w + step, y))
    return pts


def ridge_path(pts, h) -> str:
    return f"M{pts[0][0]:.0f},{h}" + "".join(f"L{x:.0f},{y:.0f}" for x, y in pts) + f"L{pts[-1][0]:.0f},{h}Z"


# ---------------------------------------------------------------- objects ---

def torii(x, y, w, color="#120d24", lit: str | None = None, sw: float = 1) -> str:
    """Torii gate, (x, y) = bottom centre."""
    h = w * .95
    p = w * .075
    d = (f"M{x - w * .36:.1f},{y} L{x - w * .33:.1f},{y - h * .86:.1f} h{p:.1f} L{x - w * .36 + p * 1.25:.1f},{y}Z"
         f"M{x + w * .36:.1f},{y} L{x + w * .33:.1f},{y - h * .86:.1f} h{-p:.1f} L{x + w * .36 - p * 1.25:.1f},{y}Z"
         f"M{x - w * .43:.1f},{y - h * .69:.1f} h{w * .86:.1f} v{h * .065:.1f} h{-w * .86:.1f}Z"
         f"M{x - w * .03:.1f},{y - h * .9:.1f} h{w * .06:.1f} v{h * .22:.1f} h{-w * .06:.1f}Z"
         f"M{x - w * .57:.1f},{y - h * 1.02:.1f} Q{x},{y - h * .9:.1f} {x + w * .57:.1f},{y - h * 1.02:.1f} L{x + w * .53:.1f},{y - h * .89:.1f} "
         f"Q{x},{y - h * .79:.1f} {x - w * .53:.1f},{y - h * .89:.1f}Z")
    s = f'<path d="{d}" fill="{color}"/>'
    if lit:
        s += (f'<path d="M{x - w * .57:.1f},{y - h * 1.02:.1f} Q{x},{y - h * .9:.1f} {x + w * .57:.1f},{y - h * 1.02:.1f}" '
              f'fill="none" stroke="{lit}" stroke-width="{sw}"/>')
    return s


def wanderer(x, y, h, color="#0a0a1c", rim="#fbe9c4", scarf="#c2415f", flip=False) -> str:
    """Original character: coat, wind-blown hair and a long scarf, seen from behind."""
    k = h / 172
    body = ("M-13,0 L-15,-4 L-13,-40 L-15,-62 L15,-62 L13,-38 L17,-4 L16,0 L5,0 L4,-5 L3,-38 L0,-52 L-3,-38 L-4,-5 L-5,0Z")
    coat = ("M-9,-141 C-17,-139 -22,-134 -23,-126 L-27,-92 C-28,-84 -25,-80 -22,-80 L-21,-64 "
            "C-24,-55 -25,-48 -24,-43 L-13,-46 L-8,-41 L3,-45 L12,-40 L22,-45 L38,-43 L44,-50 L58,-53 "
            "C44,-60 32,-68 25,-80 C28,-81 29,-86 28,-92 L23,-126 C22,-134 17,-139 9,-141Z")
    head = "M-11,-157 C-11,-148 -6,-142 0,-142 C7,-142 11,-148 11,-157 C11,-166 6,-171 0,-171 C-7,-171 -11,-166 -11,-157Z"
    hair = ("M-13,-150 L-15,-158 C-16,-170 -8,-178 2,-178 L-1,-183 C6,-181 9,-179 11,-176 L20,-179 C18,-175 17,-172 16,-169 "
            "L28,-168 C23,-164 20,-162 17,-161 L25,-154 C20,-153 17,-153 14,-153 L17,-145 L9,-147 L6,-140 L0,-145 L-5,-140 L-8,-147Z")
    tails = [("M6,-143 C24,-150 34,-134 52,-142 C68,-149 78,-140 96,-150 L92,-139 C78,-130 66,-138 52,-131 C34,-122 22,-136 6,-134Z",
              "M6,-143 C24,-140 36,-150 54,-146 C70,-142 80,-154 98,-152 L95,-141 C80,-142 70,-131 53,-134 C36,-138 24,-128 6,-134Z"),
             ("M6,-139 C20,-132 32,-126 46,-129 C58,-132 66,-122 78,-124 L72,-115 C62,-113 56,-121 44,-118 C28,-115 16,-124 5,-131Z",
              "M6,-139 C20,-138 30,-120 46,-121 C60,-122 66,-130 80,-128 L75,-119 C64,-120 58,-111 44,-111 C26,-112 18,-128 5,-131Z")]
    t = "".join(f'<path d="{a}" fill="{c}"><animate attributeName="d" dur="{d}s" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1" values="{a};{b};{a}"/></path>'
                for (a, b), c, d in zip(tails, (scarf, _mix(scarf, "#0a0a1c", .35)), (3.4, 2.7)))
    rimline = ("M-23,-126 L-27,-92 M23,-126 L28,-92 M-24,-43 L-21,-64 M58,-53 C44,-60 32,-68 25,-80 "
               "M-15,-158 C-16,-170 -8,-178 2,-178 M11,-176 L20,-179 M16,-169 L28,-168 M17,-161 L25,-154")
    sx = -k if flip else k
    return (f'<g transform="translate({x} {y}) scale({sx:.3f} {k:.3f})">{t}<path d="{body}" fill="{color}"/><path d="{coat}" fill="{color}"/>'
            f'<path d="M-12,-143 C-6,-137 7,-137 13,-143 L14,-134 C6,-129 -7,-129 -13,-134Z" fill="{scarf}"/>'
            f'<path d="{head}" fill="{color}"/><path d="{hair}" fill="{color}"/>'
            f'<path d="{rimline}" fill="none" stroke="{rim}" stroke-width="1.1" stroke-linecap="round" opacity=".75"/></g>')


def cat(x, y, h, color="#0a0a1c", rim="#fbe9c4", flip=False) -> str:
    """Sitting cat from behind, tail swishing."""
    k = h / 46
    body = ("M-13,0 C-17,-9 -13,-20 -8,-26 C-11,-30 -11,-35 -9,-38 L-10,-46 L-4,-41 C-2,-42 2,-42 4,-41 L10,-46 L9,-38 "
            "C11,-35 11,-30 8,-26 C13,-20 17,-9 13,0Z")
    a = "M11,-2 C24,2 32,-6 28,-15 C26,-20 20,-18 22,-13"
    b = "M11,-2 C26,1 30,-9 34,-16 C37,-21 43,-18 39,-13"
    sx = -k if flip else k
    return (f'<g transform="translate({x} {y}) scale({sx:.3f} {k:.3f})"><path d="{a}" fill="none" stroke="{color}" stroke-width="4.6" stroke-linecap="round">'
            f'<animate attributeName="d" dur="4.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.45;1" '
            f'keySplines=".45 0 .55 1;.45 0 .55 1" values="{a};{b};{a}"/></path><path d="{body}" fill="{color}"/>'
            f'<path d="M-8,-26 C-13,-20 -17,-9 -13,0 M8,-26 C13,-20 17,-9 13,0 M-10,-46 L-4,-41 M10,-46 L4,-41" fill="none" stroke="{rim}" stroke-width="1" opacity=".6"/></g>')


def grass(rng, crest, x0, x1, n, hmin, hmax, color, tip=None) -> str:
    """Blades along crest(x); three groups sway out of phase (CSS class .sway)."""
    groups = [[], [], []]
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = crest(x) + 3
        h = rng.uniform(hmin, hmax)
        lean = rng.uniform(-.15, .55) * h
        w = rng.uniform(1.3, 2.6)
        groups[i % 3].append(f"M{x - w:.0f},{y:.0f}Q{x + lean * .2:.0f},{y - h * .6:.0f} {x + lean:.0f},{y - h:.0f}Q{x + lean * .4 + w:.0f},{y - h * .5:.0f} {x + w:.0f},{y:.0f}Z")
    return "".join(f'<path class="sway" style="--o:-{i * 1.3}s" d="{"".join(g)}" fill="{color if i or not tip else tip}"/>' for i, g in enumerate(groups))


def blossom(x, y, r, rot, petal, heart) -> str:
    p = []
    for i in range(5):
        a = math.radians(rot + i * 72)
        l, rr = math.radians(rot + i * 72 - 34), math.radians(rot + i * 72 + 34)
        tx, ty = x + r * .84 * math.cos(a), y + r * .84 * math.sin(a)
        p.append(f"M{x:.0f},{y:.0f}Q{x + r * math.cos(l):.1f},{y + r * math.sin(l):.1f} "
                 f"{x + r * 1.02 * math.cos(a - .16):.1f},{y + r * 1.02 * math.sin(a - .16):.1f}L{tx:.1f},{ty:.1f}"
                 f"L{x + r * 1.02 * math.cos(a + .16):.1f},{y + r * 1.02 * math.sin(a + .16):.1f}"
                 f"Q{x + r * math.cos(rr):.1f},{y + r * math.sin(rr):.1f} {x:.0f},{y:.0f}")
    return f'<path d="{"".join(p)}Z" fill="{petal}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .2:.1f}" fill="{heart}"/>'


def sakura_branch(rng, pts, wood="#0d0a1c", petals=("#f7c6d8", "#eaa3c0", "#fde4ec"), heart="#b8436c", twigs=9, size=11, blooms=4) -> str:
    """Foreground branch through pts (tapering), twigs and blossom clusters."""
    n = len(pts)
    up, lo = [], []
    for i, (x, y) in enumerate(pts):
        w = 7.5 * (1 - i / n) + 1.2
        up.append((x, y - w / 2))
        lo.append((x, y + w / 2))

    def smooth(ps):
        d = f"L{ps[0][0]:.0f},{ps[0][1]:.0f}"
        for (xa, ya), (xb, yb) in zip(ps, ps[1:]):
            d += f"Q{xa:.0f},{ya:.0f} {(xa + xb) / 2:.0f},{(ya + yb) / 2:.0f}"
        return d + f"L{ps[-1][0]:.0f},{ps[-1][1]:.0f}"
    out = [f'<path d="M{smooth(up)[1:]}{smooth(lo[::-1])}Z" fill="{wood}"/>']
    fl = []
    for t in range(twigs):
        i = rng.uniform(.25, n - 1.05)
        a, f = int(i), i - int(i)
        x = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * f
        y = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * f
        ang = rng.uniform(.2, 1.25) * rng.choice([1, 1, -1]) + math.atan2(pts[-1][1] - pts[0][1], pts[-1][0] - pts[0][0])
        L = rng.uniform(24, 62)
        ex, ey = x + L * math.cos(ang), y + L * math.sin(ang)
        out.append(f'<path d="M{x:.0f},{y:.0f}Q{x + L * .5 * math.cos(ang) + 6:.0f},{y + L * .5 * math.sin(ang) - 5:.0f} {ex:.0f},{ey:.0f}" stroke="{wood}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
        for _ in range(blooms):
            fl.append((ex + rng.gauss(0, size * 1.05), ey + rng.gauss(0, size * .95), rng.uniform(.7, 1.15) * size))
    for x, y, r in fl:
        out.append(blossom(x, y, r, rng.uniform(0, 72), rng.choice(petals), heart))
    return "".join(out)


def petals(rng, n, x0, x1, height, colors=("#f7c6d8", "#eaa3c0"), drift=(120, 260), scale=(.8, 1.4)) -> str:
    """Falling petals (CSS class .petal with --dx/--dy/--r)."""
    out = []
    for _ in range(n):
        out.append(f'<g class="petal" style="--d:{rng.uniform(10, 19):.1f}s;--o:-{rng.uniform(0, 19):.1f}s;--dx:{rng.uniform(*drift):.0f}px;'
                   f'--dy:{height + 50}px;--r:{rng.choice([-1, 1]) * rng.uniform(260, 620):.0f}deg"><path transform="translate({rng.uniform(x0, x1):.0f},-20) '
                   f'scale({rng.uniform(*scale):.2f})" d="M0,0C3,-6 10,-7 13,-2L11,0L13,2C9,6 4,5 0,0Z" fill="{rng.choice(colors)}"/></g>')
    return "".join(out)


def _mix(a: str, b: str, t: float) -> str:
    ca, cb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


mix = _mix

SCENE_CSS = """
@keyframes petal{0%{transform:translate(0,0) rotate(0);opacity:0}6%{opacity:.95}88%{opacity:.85}100%{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}
@keyframes sway{0%,100%{transform:skewX(0)}50%{transform:skewX(-5deg)}}
@keyframes cl{from{transform:translateX(var(--a,-14px))}to{transform:translateX(var(--b,22px))}}
.petal{animation:petal var(--d) linear infinite;animation-delay:var(--o)}
.sway{transform-box:fill-box;transform-origin:bottom;animation:sway 4.2s ease-in-out infinite;animation-delay:var(--o)}
.cl{animation:cl var(--d,34s) ease-in-out infinite alternate}
"""
