"""Animated header (desktop + mobile composition) and footer."""
from __future__ import annotations

import math
import random

from scenery import (SCENE_CSS, cat, cumulus, full_moon, grass, milky_way, petals, poly_ridge,
                     radial, ridge_path, sakura_branch, torii, vgrad, wanderer)
from theme import GOLD, SILVER, sparkle, stars, svg_open, text_path

USER = "1fachJonaz_"
TYPING_LINES = [
    "Founder of Mooncrest Group.",
    "Minecraft clients, launchers and desktop tools.",
    "Next up: CrestClient, 27 December 2026.",
    "Create Beyond Limits.",
]


def typing(x: float, y: float, size: float, color: str = SILVER, delay: int = 1400) -> str:
    """Typewriter loop as SMIL: a clip rect and a caret stepping through real glyph advances."""
    type_ms, erase_ms, hold, gap = 58, 24, 2300, 420
    segs = []
    for line in TYPING_LINES:
        widths = [text_path(line[:i], 0, 0, size, "sans")[1] if i else 0 for i in range(len(line) + 1)]
        segs.append((line, widths, len(line) * (type_ms + erase_ms) + hold + gap))
    total = sum(d for *_, d in segs)
    s, caret_t, caret_x, t0 = [], [], [], 0
    for idx, (line, widths, dur) in enumerate(segs):
        pts = [(t0, 0)]
        t = t0
        for i in range(1, len(line) + 1):
            t += type_ms
            pts.append((t, widths[i]))
        t += hold
        for i in range(len(line) - 1, -1, -1):
            t += erase_ms
            pts.append((t, widths[i]))
        caret_t += [p[0] / total for p in pts]
        caret_x += [x + p[1] + 4 for p in pts]
        local = ([(0, 0)] if t0 else []) + pts
        kt = ";".join(f"{a / total:.5f}" for a, _ in local)
        vals = ";".join(f"{b + (3 if b else 0):.1f}" for _, b in local)
        s.append(f'<clipPath id="ty{idx}"><rect x="{x:.1f}" y="{y - size * 1.2:.1f}" width="0" height="{size * 1.7:.1f}">'
                 f'<animate attributeName="width" begin="{delay}ms" dur="{total}ms" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vals}"/></rect></clipPath>'
                 f'<g clip-path="url(#ty{idx})">{text_path(line, x, y, size, "sans", color)[0]}</g>')
        t0 += dur
    s.append(f'<g class="caret"><rect x="{x + 4}" y="{y - size * .88:.1f}" width="{size * .09:.1f}" height="{size * 1.14:.1f}" fill="{GOLD}">'
             f'<animate attributeName="x" begin="{delay}ms" dur="{total}ms" repeatCount="indefinite" calcMode="discrete" '
             f'keyTimes="{";".join(f"{a:.5f}" for a in caret_t)}" values="{";".join(f"{a:.1f}" for a in caret_x)}"/></rect></g>')
    return "".join(s)


def header(mobile: bool = False) -> str:
    W, H = (800, 900) if mobile else (1200, 600)
    # moon, hill peak and type positions for each composition
    mx, my, mr = (500, 470, 170) if mobile else (850, 262, 168)
    px, py = (500, 742) if mobile else (850, 470)
    tx, ty, ts = (56, 176, 128) if mobile else (72, 254, 118)
    rng = random.Random(20)
    css = SCENE_CSS + """
@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes up{from{transform:translateY(46px);opacity:0}to{transform:none;opacity:1}}
@keyframes draw{from{stroke-dashoffset:620}to{stroke-dashoffset:0}}
@keyframes ink{from{fill-opacity:0}to{fill-opacity:1}}
@keyframes unline{to{stroke-opacity:0}}
@keyframes grow{from{transform:scaleX(0)}to{transform:none}}
@keyframes shoot{0%,90%{transform:translate(0,0);opacity:0}91%{opacity:1}97%{opacity:.9}100%{transform:translate(-430px,190px);opacity:0}}
@keyframes ring{0%,100%{opacity:.7}50%{opacity:1}}
@keyframes lamp{0%,92%,96%,100%{opacity:1}94%{opacity:.45}}
.caret{animation:caret 1.05s step-end infinite}
.rise{animation:up 1.8s cubic-bezier(.2,.7,.2,1) both}
.name{stroke:#fff6e2;stroke-width:1.3;stroke-dasharray:620;animation:draw 1.9s ease-out both,ink .9s ease-out .9s both,unline .8s ease-out 1.7s forwards}
.rule{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out .9s both}
.shoot{animation:shoot 13s linear infinite;animation-delay:-8s}
.ring{animation:ring 7s ease-in-out infinite}
.lamp{animation:lamp 9s linear infinite}
"""
    s = [svg_open(W, H, f"{USER} — founder of Mooncrest Group. A wanderer and a cat on a hill under a full moon.", css), "<defs>"]
    s.append(vgrad("sky", (0, "#05060f"), (.28, "#0b0f2c"), (.55, "#1d1c4e"), (.76, "#453070"), (.9, "#7c4a86"), (1, "#a8648f")))
    s.append(radial("glow", "#ffeec8", .75, .3, .22) + radial("halo", "#a9a4ff", .42, .5, .14) + radial("lampg", "#ffd48a", .8, .3, .25))
    s.append(vgrad("mist", (0, "#8a6fb8", 0), (.6, "#8a6fb8", .34), (.82, "#b888b4", .5), (1, "#b888b4", 0)))
    s.append(vgrad("far", (0, "#3c3372"), (1, "#6a4c8c")) + vgrad("near", (0, "#1d1a45"), (1, "#3a2a62")) + vgrad("hill", (0, "#0d0c22"), (1, "#05050e")))
    s.append(vgrad("ttl", (0, "#fffdf6"), (.55, "#f7ecd6"), (1, "#cfc6ee")))
    s.append('<linearGradient id="gold" x1="0" x2="1"><stop offset="0" stop-color="#e6b877"/><stop offset="1" stop-color="#e6b877" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="trail" x1="1" x2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
             '<linearGradient id="veil" x1="0" x2="1"><stop offset="0" stop-color="#060717" stop-opacity=".62"/><stop offset="1" stop-color="#060717" stop-opacity="0"/></linearGradient>')
    s.append(f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#fr)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    s.append(milky_way(rng, -40, H * .62, W * .72, -60, 150, n=420))
    s.append(stars(rng, 150, 0, 0, W, H * .62, rmax=1.5, twinkle=.4, avoid=((tx - 10, ty - ts, tx + ts * 5, ty + ts * .9), (mx - mr, my - mr, mx + mr, my + mr))))
    for _ in range(6):
        s.append(sparkle(rng.uniform(40, W - 40), rng.uniform(20, ty - ts - 10), rng.uniform(4, 8), d=rng.uniform(3, 6), o=rng.uniform(0, 5)))
    s.append(f'<g class="shoot"><line x1="{W * .62:.0f}" y1="66" x2="{W * .62 + 120:.0f}" y2="13" stroke="url(#trail)" stroke-width="2" stroke-linecap="round"/></g>')

    # moon
    s.append(f'<circle cx="{mx}" cy="{my}" r="{mr * 2.7:.0f}" fill="url(#halo)"/>')
    s.append(f'<g class="ring"><circle cx="{mx}" cy="{my}" r="{mr * 1.75:.0f}" fill="url(#glow)"/></g>')
    s.append(f'<circle cx="{mx}" cy="{my}" r="{mr * 1.2:.0f}" fill="none" stroke="#ffeec8" stroke-opacity=".16"/>')
    s.append(full_moon(mx, my, mr))

    # cloud banks, lit from the moon
    cr = random.Random(4)
    base = H * .8
    far = ("#4a3d83", "#7462a8", "#b79fd0")
    near = ("#2f2a66", "#57488f", "#a78fc6")
    s.append(f'<g class="cl" style="--d:46s;--a:-10px;--b:18px" opacity=".8">'
             + cumulus(cr, W * .30, base - 30, W * .5, H * .22, *far, lx=.6, ly=-.6, n=34, peaks=3)
             + cumulus(cr, W * .99, base - 40, W * .36, H * .3, *far, lx=-.7, ly=-.5, n=30) + "</g>")
    s.append(f'<g class="cl" style="--d:34s;--a:16px;--b:-20px">'
             + cumulus(cr, W * .03, base, W * .42, H * .27, *near, lx=.7, ly=-.6, n=34)
             + cumulus(cr, W * .97, base + 10, W * .3, H * .24, *near, lx=-.7, ly=-.5, n=26) + "</g>")
    # thin stratus crossing the moon
    s.append(f'<g class="cl" style="--d:28s;--a:-30px;--b:30px" fill="#c9b4dd">'
             f'<path opacity=".5" d="M{mx - 250},{my + 62} q60,-13 130,-7 q70,-12 150,0 q80,-6 130,7 q-90,9 -170,5 q-130,9 -240,-5Z"/>'
             f'<path opacity=".34" d="M{mx - 70},{my + 90} q70,-10 130,-4 q80,-8 170,6 q-110,8 -170,3 q-80,4 -130,-5Z"/></g>')

    # mountains, mist, village lights
    r2 = random.Random(9)
    s.append(f'<path d="{ridge_path(poly_ridge(r2, H * .755, H * .075, W, H, 44, .55), H)}" fill="url(#far)"/>')
    s.append(f'<rect y="{H * .7:.0f}" width="{W}" height="{H * .16:.0f}" fill="url(#mist)"/>')
    pts = poly_ridge(r2, H * .835, H * .05, W, H, 34, .5)
    s.append(f'<path d="{ridge_path(pts, H)}" fill="url(#near)"/>')
    s.append(torii(W * (.2 if mobile else .43), H * .842, 60 if mobile else 66, "#15112f", "#e9c9d8", 1.2))
    lights = []
    for _ in range(46):
        lx = r2.gauss(W * .28, W * .16)
        ly = r2.uniform(H * .87, H * .93)
        lights.append(f'<rect x="{lx:.0f}" y="{ly:.0f}" width="{r2.choice([2, 3, 3, 4])}" height="{r2.choice([2, 3])}" fill="{r2.choice(["#ffd98f", "#ffc46b", "#ffeccc"])}" opacity="{r2.uniform(.45, 1):.2f}"/>')
    s.append(f'<g class="lamp">{"".join(lights)}</g>')

    # utility poles with sagging cables
    pc = "#120f2a"
    poles = [(W * .485, H * .9, 56), (W * .39, H * .91, 42)] if not mobile else [(W * .3, H * .9, 80), (W * .12, H * .91, 58)]
    for x, y, h in poles:
        s.append(f'<path d="M{x:.0f},{y + 40:.0f} V{y - h:.0f} M{x - h * .2:.0f},{y - h * .9:.0f} h{h * .4:.0f} M{x - h * .15:.0f},{y - h * .75:.0f} h{h * .3:.0f}" stroke="{pc}" stroke-width="{h * .045:.1f}" fill="none"/>')
    ch = [(x, y - h * .9) for x, y, h in poles] + [(-30, H * .86)]
    for (xa, ya), (xb, yb) in zip([(W + 60, H * .7)] + ch, ch):
        for o in (0, 9):
            s.append(f'<path d="M{xa:.0f},{ya + o:.0f} Q{(xa + xb) / 2:.0f},{max(ya, yb) + 20 + o:.0f} {xb:.0f},{yb + o:.0f}" stroke="{pc}" stroke-width="1" fill="none" opacity=".85"/>')

    # foreground hill
    spread = W * (.42 if mobile else .27)

    def crest(x):
        return py + (H - py + 24) * (1 - math.exp(-((x - px) / spread) ** 2)) - 3 * math.sin(x / 37)
    hill = f"M-20,{H + 5}" + "".join(f"L{x},{crest(x):.1f}" for x in range(-20, W + 41, 14)) + f"L{W + 40},{H + 5}Z"
    s.append(f'<path d="{hill}" fill="url(#hill)"/>')
    rim = "M" + "L".join(f"{x},{crest(x):.1f}" for x in range(int(px - spread * .9), int(px + spread * .9), 14))
    s.append(f'<path d="{rim}" fill="none" stroke="#f3d9b4" stroke-opacity=".35" stroke-width="1.4"/>')
    s.append(wanderer(px + 14, py + 5, 196 if mobile else 184))
    s.append(cat(px - 58, py + 7, 54 if mobile else 50))
    s.append(grass(rng, crest, px - spread * 1.5, px + spread * 1.5, 230, 9, 30, "#0b0a1d", "#1c1838"))
    for _ in range(14):
        fx = rng.uniform(px - spread, px + spread)
        s.append(f'<g class="fly" style="--d:{rng.uniform(6, 11):.1f}s;--o:-{rng.uniform(0, 10):.1f}s;--dx:{rng.uniform(-25, 25):.0f}px">'
                 f'<circle cx="{fx:.0f}" cy="{crest(fx) - 8:.0f}" r="9" fill="url(#lampg)"/><circle cx="{fx:.0f}" cy="{crest(fx) - 8:.0f}" r="1.7" fill="#fff1cf"/></g>')

    # sakura framing the shot
    br = random.Random(12)
    if mobile:
        s.append(sakura_branch(br, [(W + 30, 330), (W - 50, 322), (W - 120, 290), (W - 200, 300), (W - 262, 282)], twigs=10, size=12))
    else:
        s.append(sakura_branch(br, [(W + 30, 30), (W - 70, 58), (W - 150, 50), (W - 240, 84), (W - 330, 78), (W - 395, 98)], twigs=14, size=11.5, blooms=5))
    s.append(petals(rng, 15, -120, W - 120, H))

    # type
    if not mobile:
        s.append(f'<rect width="{W * .5:.0f}" height="{H}" fill="url(#veil)"/>')
    s.append(f'<g class="rise">{text_path("MOONCREST GROUP  ·  FOUNDER", tx + 6, ty - ts * .98, 19 if mobile else 16, "sans600", "#d5d9f2", ls=6)[0]}</g>')
    name, nw = text_path(USER, tx, ty, ts, "serif", "url(#ttl)", ls=1, extra=' class="name"')
    s.append(name)
    s.append(f'<rect class="rule" x="{tx + 6}" y="{ty + ts * .27:.0f}" width="{nw * .92:.0f}" height="2.2" fill="url(#gold)"/>')
    s.append(typing(tx + 6, ty + ts * .27 + (56 if mobile else 48), 29 if mobile else 25))
    s.append("</g>")
    s.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="28" fill="none" stroke="#c7b8ff" stroke-opacity=".22" stroke-width="1.5"/></svg>')
    return "".join(s)
