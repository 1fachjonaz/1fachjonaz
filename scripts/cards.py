"""Project cards. Each project owns one small scene; copy lives in PROJECTS."""
from __future__ import annotations

import json
import math
import random

from scenery import (SCENE_CSS, brush, cumulus, full_moon, milky_way, mix, petals, poly_ridge,
                     radial, ridge_path, torii, vgrad)
from theme import GOLD, ROOT, sparkle, stars, svg_open, text_path

CSS = SCENE_CSS + """
@keyframes dot{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
@keyframes flame{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.8)}}
@keyframes eq{0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}}
@keyframes roll{to{transform:translateX(var(--roll))}}
@keyframes scan{0%,100%{transform:translateX(0)}50%{transform:translateX(var(--scan))}}
.dot{animation:dot 2s ease-in-out infinite}
.bob{animation:bob 7s ease-in-out infinite;animation-delay:var(--o,0s)}
.flame{transform-box:fill-box;transform-origin:top;animation:flame .28s linear infinite}
.eq{transform-box:fill-box;transform-origin:bottom;animation:eq var(--d) ease-in-out infinite;animation-delay:var(--o)}
"""


# ------------------------------------------------------------ Runyx Client ---

def voxel_island(rng, cx, cy, s, top="#4b8079", leaf=("#ff9cc4", "#ff7db2", "#ffc3da", "#f7639f"),
                 pond="#74d4ff", rock=("#5b4260", "#3d3557"), trunk="#6b3f52") -> str:
    """Floating block island with a blossom tree; hidden faces are culled, rest painted back to front."""
    R = 7
    vox = {}
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            d = math.hypot(x, y) + rng.uniform(-.5, .5)
            if d > R:
                continue
            h = 1 if (x < -2 and y < 1 and d < 6) else 0
            depth = int((R - d) * .8 + rng.uniform(0, 1.6)) + 1
            for z in range(-depth, h + 1):
                vox[x, y, z] = top if z == h else (rock[0] if z > h - 2 else rock[1])
    for x, y in [(3, 1), (3, 2), (4, 1), (4, 2), (2, 2), (3, 3), (4, 3)]:      # pond
        if (x, y, 0) in vox:
            vox[x, y, 0] = pond
    tx, ty = -2, -2
    for z in range(2, 8):
        vox[tx, ty, z] = trunk
    vox[tx + 1, ty, 6] = vox[tx, ty + 1, 5] = trunk
    for x in range(-6, 4):
        for y in range(-6, 4):
            for z in range(6, 13):
                q = ((x - tx) / 4.1) ** 2 + ((y - ty) / 4.1) ** 2 + ((z - 9) / 2.9) ** 2
                if q + rng.uniform(-.14, .2) < 1:
                    vox.setdefault((x, y, z), rng.choice(leaf))
    for x, y in [(4, -3), (0, 5), (-5, 3)]:                                     # lanterns
        z = 1
        while (x, y, z) in vox:
            z += 1
        if (x, y, z - 1) in vox:
            vox[x, y, z], vox[x, y, z + 1] = "#4b3a55", "#ffd98a"
    for x, y in [(1, -5), (5, 0), (-1, 4), (2, 5), (-4, 1), (-6, 0), (1, 0)]:   # flowers
        z = 1
        while (x, y, z) in vox:
            z += 1
        if (x, y, z - 1) in vox and vox[x, y, z - 1] == top and rng.random() < .9:
            vox[x, y, z] = "~" + rng.choice([leaf[2], leaf[0], "#ffe08a"])
    a, b = s * .866, s * .5
    out, glows = [], []
    for (x, y, z), c in sorted(vox.items(), key=lambda v: (v[0][0] + v[0][1] + v[0][2], v[0][2])):
        px, py = cx + (x - y) * a, cy + (x + y) * b - z * s
        if c[0] == "~":
            out.append(f'<path d="M{px - 2:.1f},{py + b:.1f}v{-s * .55:.1f}h4v{s * .55:.1f}Z" fill="{c[1:]}"/>')
            continue
        solid = lambda p: p in vox and vox[p][0] != "~"
        lit = c == "#ffd98a"
        j = 0 if lit else rng.uniform(-.06, .06)
        base = mix(c, "#ffffff" if j > 0 else "#000000", abs(j))
        if not solid((x, y, z + 1)):
            out.append(f'<path d="M{px:.1f},{py:.1f}l{a:.1f},{b:.1f}l{-a:.1f},{b:.1f}l{-a:.1f},{-b:.1f}Z" fill="{mix(base, "#ffe9f4", .22)}"/>')
        if not solid((x, y + 1, z)):
            out.append(f'<path d="M{px - a:.1f},{py + b:.1f}l{a:.1f},{b:.1f}v{s:.1f}l{-a:.1f},{-b:.1f}Z" fill="{base if lit else mix(base, "#1a0b2e", .3)}"/>')
        if not solid((x + 1, y, z)):
            out.append(f'<path d="M{px + a:.1f},{py + b:.1f}l{-a:.1f},{b:.1f}v{s:.1f}l{a:.1f},{-b:.1f}Z" fill="{base if lit else mix(base, "#1a0b2e", .5)}"/>')
        if lit:
            glows.append(f'<circle cx="{px:.0f}" cy="{py + s:.0f}" r="{s * 3.4:.0f}" fill="url(#lamp)"/>')
    return f'<g stroke-linejoin="round">{"".join(out)}</g>{"".join(glows)}'


RUNYX_LYNX = json.loads((ROOT / "assets/brand/runyx-lynx.json").read_text())   # Runyx Client logo: [fill, path], about 230 x 248
# Emberlynx Group logo, 100 x 100: lynx eye outline and its flame-shaped pupil
EYE = "M3,64C16,32 49,13 97,15C96,57 70,87 37,87C21,87 10,79 3,64Z"
PUPIL = "M62,27C68,44 68,61 51,77C39,68 38,53 48,43C55,37 60,33 62,27Z"


def lynx(cx, cy, size) -> str:
    """Runyx Client logo centred on (cx, cy), size = height in px."""
    k = size / 248
    return (f'<g transform="translate({cx - 120 * k:.1f} {cy - 114 * k:.1f}) scale({k:.4f})">'
            + "".join(f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width=".5"/>' for c, d in RUNYX_LYNX) + "</g>")


def scene_runyx(W, H, rng, a, b):
    """Ember version of a voxel world: maple tree, lava pond, the Runyx lynx glowing in the sky."""
    wide = W > 1000
    ix, iy = (W * .7, H * .57) if wide else (W * .42, H * .445)
    g = ["<defs>" + vgrad("sk", (0, "#0b0808"), (.45, "#26100c"), (.8, "#7a2a16"), (1, "#d9582b")) + radial("mg", "#ff7a45", .6, .35, .24)
         + radial("lamp", "#ffc46b", .75, .3, .22) + "</defs>",
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>',
         stars(rng, 100, 0, 0, W, H * .7, color="#ffe3d0", twinkle=.35, avoid=((40, 100, 700, 380),) if wide else ())]
    k = 1.95 if wide else 1.75
    mx, my = (W * .895, H * .36) if wide else (W * .79, H * .27)
    g.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{k * 125:.0f}" fill="url(#mg)"/>' + lynx(mx, my, k * 112))
    tones = ("#2a100c", "#7d2e1b", "#ff9a62")
    g.append(f'<g class="cl" style="--d:40s">{cumulus(rng, W * .92, H * .99, W * .42, H * .36, *tones, lx=-.2, ly=-.9)}'
             f'{cumulus(rng, W * .4, H * 1.02, W * .5, H * .26, *tones, lx=.7, ly=-.6)}</g>')
    island = voxel_island(rng, ix, iy, 15, "#5d5148", ("#ff8a4c", "#f0652f", "#ffb877", "#d9481f"), "#ffc04d", ("#4a332f", "#2c1f22"), "#4d2c22")
    g.append(f'<g class="bob">{island}</g>')
    for dx, dy, o in [(-225, 34, 2), (218, 98, 4), (-150, 118, 5.5)]:
        q = 11
        x, y = ix + dx, iy + dy
        g.append(f'<g class="bob" style="--o:-{o}s"><path d="M{x},{y}l{q},{q * .58:.1f}l{-q},{q * .58:.1f}l{-q},{-q * .58:.1f}Z" fill="#ffb877"/>'
                 f'<path d="M{x - q},{y + q * .58:.1f}l{q},{q * .58:.1f}v{q}l{-q},{-q * .58:.1f}Z" fill="#b8431f"/>'
                 f'<path d="M{x + q},{y + q * .58:.1f}l{-q},{q * .58:.1f}v{q}l{q},{-q * .58:.1f}Z" fill="#7a2a16"/></g>')
    for _ in range(26):                              # rising embers
        x, y = rng.uniform(W * (.5 if wide else .05), W), rng.uniform(H * .35, H * .95)
        g.append(f'<g class="fly" style="--d:{rng.uniform(4, 8):.1f}s;--o:-{rng.uniform(0, 8):.1f}s;--dx:{rng.uniform(-30, 30):.0f}px"><circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(1.2, 2.8):.1f}" fill="{rng.choice(["#ffb877", "#ff8a4c", "#ffe0b0"])}"/></g>')
    g.append(petals(rng, 9, W * (.6 if wide else .1), W, H, ("#ff8a4c", "#ffb877"), (-90, 60)))
    return "".join(g)


# ---------------------------------------------------------------- launcher ---

def scene_launcher(W, H, rng, a, b):
    x, y = W * .66, H * .3
    g = ["<defs>" + vgrad("sk", (0, "#050817"), (.5, "#101c4a"), (.85, "#2f4a96"), (1, "#7d8fd6")) + radial("fl", "#ffd48a", .9, .3, .35)
         + radial("mg", "#cfe0ff", .5, .35, .15) + vgrad("fire", (0, "#fff6da"), (.3, "#ffd070"), (1, "#ff7a3c", 0))
         + vgrad("tr", (0, "#ffe2a8", .9), (1, "#8fa3ff", .0)) + "</defs>", f'<rect width="{W}" height="{H}" fill="url(#sk)"/>',
         milky_way(rng, 0, H * .6, W * .8, 0, 90, 200), stars(rng, 80, 0, 0, W, H * .7, twinkle=.4)]
    g.append(f'<circle cx="{W * .2:.0f}" cy="{H * .32:.0f}" r="90" fill="url(#mg)"/>' + full_moon(W * .2, H * .32, 27, "#eaf1ff", "#b9c8ee", "#93a5d6", "sm"))
    # constellation of a rocket path
    pts = [(W * .33, H * .3), (W * .42, H * .16), (W * .53, H * .2), (W * .85, H * .1), (W * .93, H * .26)]
    g.append(f'<path d="M{"L".join(f"{p[0]:.0f},{p[1]:.0f}" for p in pts)}" stroke="#cfe0ff" stroke-opacity=".3" stroke-dasharray="3 6" fill="none"/>')
    g += [sparkle(px, py, 5, "#eaf1ff", d=3 + i, o=i) for i, (px, py) in enumerate(pts)]
    g.append(f'<path d="{ridge_path(poly_ridge(rng, H * .66, 26, W, H, 40), H)}" fill="#1a2760"/>')
    g.append(f'<circle cx="{x}" cy="{y + 96}" r="86" fill="url(#fl)"/>')
    g.append(f'<g class="cl" style="--d:18s;--a:-5px;--b:5px">{cumulus(rng, W * .5, H * .76, W * 1.3, H * .3, "#2b3a7c", "#7f8fd4", "#ffe2b0", lx=0, ly=-1, at=[(.12, .5, .1), (.32, .62, .12), (.25, .5, .3), (-.5, .22, .3)])}</g>')
    # rocket
    g.append(f'<g class="bob"><g transform="translate({x} {y}) rotate(4)">'
             '<path class="flame" d="M-13,58 Q0,66 13,58 Q12,96 0,128 Q-12,96 -13,58Z" fill="url(#fire)"/>'
             '<path d="M-20,22 L-40,58 L-38,70 L-16,56Z M20,22 L40,58 L38,70 L16,56Z" fill="#e6b877"/><path d="M20,22 L40,58 L38,70 L16,56Z" fill="#b98848"/>'
             '<path d="M0,-74 C19,-50 26,-22 25,10 C24,32 20,50 15,60 L-15,60 C-20,50 -24,32 -25,10 C-26,-22 -19,-50 0,-74Z" fill="#f4f6ff"/>'
             '<path d="M0,-74 C19,-50 26,-22 25,10 C24,32 20,50 15,60 L3,60 C10,40 12,20 12,0 C12,-30 8,-54 0,-74Z" fill="#aebae6"/>'
             '<path d="M0,-74 C9,-62 16,-50 20,-36 L-20,-36 C-16,-50 -9,-62 0,-74Z" fill="#e6b877"/>'
             '<circle cy="-8" r="13" fill="#24316e"/><circle cy="-8" r="13" fill="none" stroke="#e6b877" stroke-width="3"/>'
             '<path d="M-2,-17 a9,9 0 1,0 9,13 a7.4,7.4 0 0,1 -9,-13Z" fill="#fff4d6"/>'
             '<path d="M-4,34 h8 v34 l-4,8 l-4,-8Z" fill="#b98848"/></g></g>')
    return "".join(g)


# ------------------------------------------------------------ Crest Studios ---

def scene_studios(W, H, rng, a, b):
    cx, cy, r = W * .713, H * .31, 70
    hz = H * .535
    g = ["<defs>" + vgrad("sk", (0, "#160a24"), (.3, "#4a1838"), (.48, "#b2463c"), (.54, "#ffb26b"), (.541, "#5a2440"), (1, "#12081c"))
         + radial("sg", "#ffd9a0", .85, .32, .4) + vgrad("sun", (0, "#fff3d0"), (1, "#ff9a5c")) + f'<clipPath id="ap"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>', stars(rng, 40, 0, 0, W, H * .22, twinkle=.4)]
    g.append(f'<circle cx="{cx}" cy="{cy}" r="200" fill="url(#sg)"/>')
    g.append(f'<clipPath id="hz"><rect width="{W}" height="{hz:.0f}"/></clipPath><g clip-path="url(#hz)"><g class="cl" style="--d:36s">{cumulus(rng, W * .12, hz, W * .46, H * .24, "#5a1f3c", "#b04a4a", "#ffc58a", lx=.7, ly=-.5)}'
             f'{cumulus(rng, W * .98, hz, W * .3, H * .2, "#5a1f3c", "#b04a4a", "#ffc58a", lx=-.8, ly=-.3)}</g></g>')
    # sun as a lens iris
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 13}" fill="#1b0d1e"/><circle cx="{cx}" cy="{cy}" r="{r + 13}" fill="none" stroke="#ffcf9a" stroke-width="2"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 5}" fill="none" stroke="#ff8a5c" stroke-dasharray="2 7" stroke-width="4" opacity=".8"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sun)"/><g clip-path="url(#ap)"><g class="spin" style="--d:50s"><circle cx="{cx}" cy="{cy}" r="{r * 1.6}" fill="none"/>')
    n, inner = 7, r * .5
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (cx + inner * math.cos(t0), cy + inner * math.sin(t0))
        p1 = (cx + inner * math.cos(t1), cy + inner * math.sin(t1))
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        q = (p0[0] + dx * 4.2, p0[1] + dy * 4.2)
        q0 = (cx + 3 * r * math.cos(t0 + .2), cy + 3 * r * math.sin(t0 + .2))
        g.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f}L{q[0]:.1f},{q[1]:.1f}L{q0[0]:.1f},{q0[1]:.1f}Z" fill="{mix("#3a1730", "#7a2f3e", k / n)}" stroke="#ffb27a" stroke-opacity=".55" stroke-width="1"/>')
    g.append("</g></g>")
    # sea: sun glitter as an audio meter
    for i in range(46):
        x = W * (i + .5) / 46
        near = math.exp(-((x - cx) / (W * .2)) ** 2)
        h = 5 + 40 * near * rng.uniform(.5, 1) + rng.uniform(0, 7)
        g.append(f'<rect class="eq" style="transform-origin:top;--d:{rng.uniform(1.1, 2.4):.2f}s;--o:-{rng.uniform(0, 2):.2f}s" x="{x - 3:.1f}" y="{hz + 3:.0f}" width="6" height="{h:.0f}" rx="3" '
                 f'fill="{mix("#c4555a", "#ffe0a8", near)}" opacity="{.3 + .6 * near:.2f}"/>')
    # viewfinder
    L = 26
    x0, y0, x1, y1 = W * .713 - 138, 34, W * .713 + 138, hz - 14
    g.append(f'<path d="M{x0},{y0 + L}V{y0}h{L} M{x1 - L},{y0}H{x1}v{L} M{x0},{y1 - L}V{y1}h{L} M{x1 - L},{y1}H{x1}v{-L}" stroke="#fff1dc" stroke-width="2.4" fill="none" opacity=".85"/>')
    g.append(f'<circle class="dot" cx="{x1 - 78}" cy="{y0 + 25}" r="6.5" fill="#ff4358"/>' + text_path("REC", x1 - 63, y0 + 31, 17, "sans600", "#fff1dc", ls=2)[0])
    return "".join(g)


# --------------------------------------------------------------- Moon Clips ---

def scene_clips(W, H, rng, a, b):
    cx, cy = W * .6, H * .32
    fw, fh, pitch = 128, 96, 142
    g = ["<defs>" + vgrad("sk", (0, "#040a1a"), (.55, "#0b2a50"), (1, "#2f78a8")) + radial("mg", "#aee4ff", .65, .35, .22)
         + f'<clipPath id="fc"><rect x="{-fw / 2}" y="{-fh / 2}" width="{fw}" height="{fh}" rx="7"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>', stars(rng, 90, 0, 0, W, H * .7, twinkle=.4), f'<circle cx="{cx}" cy="{cy}" r="230" fill="url(#mg)"/>']
    g.append(f'<g class="cl" style="--d:38s">{cumulus(rng, W * .2, H * .72, W * .6, H * .26, "#123a63", "#3f86b4", "#c4efff", lx=.6, ly=-.7)}'
             f'{cumulus(rng, W * .95, H * .74, W * .5, H * .3, "#123a63", "#3f86b4", "#c4efff", lx=-.6, ly=-.7)}</g>')
    # film strip: 8 moon phases, rolls by a full cycle and loops seamlessly
    strip = [f'<rect x="-900" y="{-fh / 2 - 22}" width="3400" height="{fh + 44}" fill="#050b18"/>']
    holes = "".join(f"M{x},{-fh / 2 - 15}h11v8h-11ZM{x},{fh / 2 + 7}h11v8h-11Z" for x in range(-900, 2500, 23))
    strip.append(f'<path d="{holes}" fill="#8fd6ff" opacity=".55"/>')
    for i in range(-5, 16):
        ph = ((i + 4) % 8) / 8
        x = i * pitch
        mr = 27
        k = math.cos(2 * math.pi * ph)
        side = 1 if ph < .5 else 0
        lit = f"M0,{-mr}A{mr},{mr} 0 0,{side} 0,{mr}A{abs(k) * mr:.1f},{mr} 0 0,{(1 if k < 0 else 0) if side else (0 if k < 0 else 1)} 0,{-mr}Z"
        strip.append(f'<g transform="translate({x} 0)"><g clip-path="url(#fc)"><rect x="{-fw / 2}" y="{-fh / 2}" width="{fw}" height="{fh}" fill="{("#12315a", "#173e6b")[i % 2]}"/>'
                     f'<circle r="{mr}" fill="#0b1f3d"/><path d="{lit}" fill="#f2fbff"/><path d="M-70,50 L-40,24 L-18,38 L14,18 L44,36 L70,22 V60 H-70Z" fill="#081628"/></g></g>')
    g.append(f'<g transform="translate({cx} {cy}) rotate(-9)"><g style="--roll:{-8 * pitch}px;animation:roll 46s linear infinite">{"".join(strip)}</g>'
             f'<rect x="{-fw / 2 - 9}" y="{-fh / 2 - 30}" width="{fw + 18}" height="{fh + 60}" rx="12" fill="none" stroke="#d6f3ff" stroke-width="3"/>'
             f'<path d="M-9,{-fh / 2 - 46} h18 l-9,12Z" fill="#d6f3ff"/></g>')
    return "".join(g)


# ----------------------------------------------------------- Emberlynx Group ---

def scene_group(W, H, rng, a, b):
    """The Emberlynx eye opening in the dark: fur, burning iris, breathing pupil, embers."""
    k = 3.05
    cx, cy = W * .6, H * .325
    ix, iy = 52, 52                                   # iris centre in logo units
    g = ["<defs>" + vgrad("sk", (0, "#080605"), (.6, "#150a07"), (1, "#3a160b")) + radial("mg", "#ff6a1f", .5, .4, .16)
         + '<radialGradient id="ir" gradientUnits="userSpaceOnUse" cx="52" cy="52" r="36"><stop offset="0" stop-color="#fff0b0"/><stop offset=".34" stop-color="#ffc04d"/>'
           '<stop offset=".62" stop-color="#ff6a1f"/><stop offset=".88" stop-color="#a62c08"/><stop offset="1" stop-color="#2a0d06"/></radialGradient>'
         + f'<clipPath id="ey"><path d="{EYE}"/></clipPath></defs>', f'<rect width="{W}" height="{H}" fill="url(#sk)"/>',
         stars(rng, 36, 0, 0, W, H * .6, color="#ffcfae", rmax=1.1, twinkle=.5), f'<ellipse cx="{cx}" cy="{cy}" rx="290" ry="200" fill="url(#mg)"/>']
    g.append(f'<g transform="translate({cx - 50 * k:.1f} {cy - 51 * k:.1f}) scale({k})">')
    # fur: strokes leaving the lids, swept along the eye's axis
    tones = {"#7a2a0e": [], "#b8481a": [], "#4a1a0c": [], "#ff8a3c": []}
    for _ in range(300):
        th = rng.uniform(0, 2 * math.pi)
        x, y = 50 + 47 * math.cos(th) * .98, 51 + 30 * math.sin(th)
        ca, sa = math.cos(-.52), math.sin(-.52)       # the eye is tilted by about 30 degrees
        x, y = 50 + (x - 50) * ca - (y - 51) * sa, 51 + (x - 50) * sa + (y - 51) * ca
        up = math.sin(th) < 0
        ang = math.radians(205 if up else 38) + rng.gauss(0, .08) + (th - (4.7 if up else 1.6)) * .16
        L = rng.uniform(9, 27)
        tones[rng.choice(["#7a2a0e", "#7a2a0e", "#b8481a", "#4a1a0c", "#4a1a0c", "#ff8a3c"])].append(
            f"M{x:.1f},{y:.1f}q{L * .5 * math.cos(ang):.1f},{L * .5 * math.sin(ang) - 1:.1f} {L * math.cos(ang):.1f},{L * math.sin(ang):.1f}")
    g += [f'<path d="{"".join(d)}" stroke="{c}" stroke-width=".55" stroke-linecap="round" fill="none" opacity="{.4 if c == "#ff8a3c" else .75}"/>' for c, d in tones.items()]
    g.append(f'<path d="{EYE}" fill="#0a0504"/><g clip-path="url(#ey)"><circle cx="{ix}" cy="{iy}" r="36" fill="url(#ir)"/>')
    fibres = {"#fff0b0": [], "#ff9a3c": [], "#7a1f06": [], "#2a0d06": []}
    for i in range(190):                              # iris fibres
        th = 2 * math.pi * i / 190 + rng.uniform(-.02, .02)
        c = rng.choice(["#fff0b0", "#ff9a3c", "#ff9a3c", "#7a1f06", "#7a1f06", "#2a0d06"])
        r0, r1 = (rng.uniform(8, 13), rng.uniform(17, 27)) if c == "#fff0b0" else (rng.uniform(12, 22), rng.uniform(26, 36))
        w = rng.uniform(.012, .03)
        fibres[c].append(f"M{ix + r0 * math.cos(th - w):.1f},{iy + r0 * math.sin(th - w):.1f}L{ix + r1 * math.cos(th):.1f},{iy + r1 * math.sin(th):.1f}L{ix + r0 * math.cos(th + w):.1f},{iy + r0 * math.sin(th + w):.1f}Z")
    g += [f'<path d="{"".join(d)}" fill="{c}" opacity=".72"/>' for c, d in fibres.items()]
    g.append(f'<path d="{EYE}" fill="none" stroke="#050201" stroke-width="7" opacity=".55"/>'
             f'<g transform="translate({ix} {iy})"><g><animateTransform attributeName="transform" type="scale" dur="7s" repeatCount="indefinite" calcMode="spline" '
             f'keyTimes="0;.45;.6;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1" values="1 1;.74 1;.74 1;1 1"/><path transform="translate({-ix} {-iy})" d="{PUPIL}" fill="#080302" stroke="#ffd98a" stroke-width=".7"/></g></g>'
             f'<ellipse cx="39" cy="38" rx="5" ry="2.6" transform="rotate(-28 39 38)" fill="#fff4dc" opacity=".8"/></g>'
             f'<path d="{EYE}" fill="none" stroke="#ff7a2c" stroke-width="1.3"/></g>')
    for _ in range(20):
        x, y = rng.uniform(W * .1, W), rng.uniform(H * .2, H * .72)
        g.append(f'<g class="fly" style="--d:{rng.uniform(4, 8):.1f}s;--o:-{rng.uniform(0, 8):.1f}s;--dx:{rng.uniform(-30, 30):.0f}px"><circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(1.1, 2.5):.1f}" fill="{rng.choice(["#ffb877", "#ff7a2c", "#ffe0b0"])}"/></g>')
    return "".join(g)


# ------------------------------------------------------------------ planned ---

def scene_engine(W, H, rng, a, b):
    hz = H * .47
    g = ["<defs>" + vgrad("sk", (0, "#080616"), (.6, "#2a1a66"), (1, "#6b48c9")) + radial("mg", "#c9b8ff", .7, .35, .25) + f'<clipPath id="hf"><rect x="{W * .5}" width="{W}" height="{H}"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>', stars(rng, 60, 0, 0, W, hz, twinkle=.4),
         f'<circle cx="{W * .5}" cy="{hz * .56:.0f}" r="150" fill="url(#mg)"/><circle cx="{W * .5}" cy="{hz * .56:.0f}" r="54" fill="none" stroke="#e2d8ff" stroke-dasharray="3 5" stroke-width="1.6"/>',
         f'<g clip-path="url(#hf)">{full_moon(W * .5, hz * .56, 54, "#f7f2ff", "#cbb9ff", "#a793e6", "em")}</g>']
    cols, rows = 9, 4
    P = [[(W * (i - .5) / (cols - 2) + (rng.uniform(-9, 9)), hz + 74 - j * 34 - (rng.uniform(8, 44) * (j > 0)) * (1.25 - abs(i / (cols - 1) - .5))) for i in range(cols)] for j in range(rows)]
    wire, fill = [], []
    for j in range(rows - 1):
        for i in range(cols - 1):
            q = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                d = "M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in tri) + "Z"
                wire.append(d)
                fill.append(f'<path d="{d}" fill="{mix("#2b1b66", "#b49bff", rng.uniform(.05, .75) * (.45 + j * .2))}"/>')
    g.append(f'<path d="{"".join(wire)}" fill="#0f0a2a" stroke="#b49bff" stroke-width="1.1" stroke-opacity=".85"/><g clip-path="url(#hf)">{"".join(fill)}</g>')
    g.append(f'<rect y="{hz + 72:.0f}" width="{W}" height="{H}" fill="#0f0a2a"/>')
    for i in range(-9, 10):
        g.append(f'<path d="M{W / 2 + i * 16},{hz + 72:.0f}L{W / 2 + i * 120},{H}" stroke="#9b7dff" stroke-opacity=".35"/>')
    y, st = hz + 76, 7
    while y < H:
        g.append(f'<path d="M0,{y:.0f}H{W}" stroke="#9b7dff" stroke-opacity=".35"/>')
        y += st
        st *= 1.35
    g.append(f'<g style="--scan:0px"><path d="M{W * .5},26V{hz + 72:.0f}" stroke="#f0eaff" stroke-width="2"/><path d="M{W * .5 - 8},{hz * .56 - 6:.0f}l-8,6l8,6M{W * .5 + 8},{hz * .56 - 6:.0f}l8,6l-8,6" stroke="#f0eaff" stroke-width="2.2" fill="none"/></g>')
    return "".join(g)


def scene_filenest(W, H, rng, a, b):
    cx, cy = W * .5, H * .43
    g = ["<defs>" + vgrad("sk", (0, "#04100f"), (.6, "#0c3a35"), (1, "#2c8a6c")) + radial("mg", "#c8f7e4", .6, .35, .22) + radial("fg", "#7dffcf", .5, .35, .2) + "</defs>",
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>', stars(rng, 60, 0, 0, W, H * .5, twinkle=.4),
         f'<circle cx="{cx + 40}" cy="{cy - 80}" r="190" fill="url(#mg)"/>', full_moon(cx + 40, cy - 82, 82, "#f2fff9", "#bfeed9", "#93cdb4", "nm")]
    g.append(f'<g class="cl" style="--d:36s">{cumulus(rng, W * .15, H * .66, W * .9, H * .2, "#0e3f39", "#2f8a70", "#c8f7e4", lx=.4, ly=-.8)}{cumulus(rng, W * .95, H * .68, W * .8, H * .22, "#0e3f39", "#2f8a70", "#c8f7e4", lx=-.4, ly=-.8)}</g>')
    # branch
    g.append(f'<path d="M-10,{cy + 96} C{W * .25},{cy + 66} {W * .5},{cy + 92} {W * .72},{cy + 70} S{W * .95},{cy + 50} {W + 10},{cy + 26} L{W + 10},{cy + 42} C{W * .9},{cy + 72} {W * .6},{cy + 102} {W * .4},{cy + 96} S{W * .1},{cy + 106} -10,{cy + 122}Z" fill="#061512"/>')

    def folder(x, y, w, c, op):
        h = w * .72
        return (f'<path d="M{x},{y + 7} q0,-7 7,-7 h{w * .3:.0f} l8,9 h{w * .7 - 22:.0f} q7,0 7,7 v{h - 22:.0f} q0,7 -7,7 h{-w + 14:.0f} q-7,0 -7,-7Z" fill="{mix(c, "#04201b", .45)}"/>'
                f'<path d="M{x},{y + 22} h{w} v{h - 20:.0f} q0,7 -7,7 h{-w + 14} q-7,0 -7,-7Z" fill="{c}" opacity="{op}"/><path d="M{x},{y + 22} h{w}" stroke="#effff8" stroke-width="1.4"/>')
    g.append(f'<circle cx="{cx}" cy="{cy + 20}" r="130" fill="url(#fg)"/>')
    for dx, dy, w, c, o in [(-88, 2, 74, "#4fd1a1", 0), (16, -8, 80, "#3db88c", 2.1), (-38, -46, 82, "#c8f7e4", 4)]:
        g.append(f'<g class="bob" style="--o:-{o}s">{folder(cx + dx, cy + dy, w, c, .96)}</g>')
    # nest
    nest = []
    for i in range(34):
        s1 = rng.uniform(86, 116)
        yy = cy + rng.uniform(46, 66)
        nest.append(f'<path d="M{cx - s1:.0f},{yy:.0f}Q{cx + rng.uniform(-24, 24):.0f},{cy + rng.uniform(84, 128):.0f} {cx + rng.uniform(86, 116):.0f},{cy + rng.uniform(46, 66):.0f}" stroke="{rng.choice(["#1f6b55", "#4fd1a1", "#0c3029", "#2c8a6c", "#0c3029"])}" stroke-width="{rng.uniform(1.6, 3.6):.1f}" stroke-linecap="round"/>')
    g.append(f'<path d="M{cx - 98},{cy + 56} Q{cx},{cy + 128} {cx + 98},{cy + 56} Q{cx},{cy + 84} {cx - 98},{cy + 56}Z" fill="#0c3029"/><g fill="none">{"".join(nest)}</g>')
    for lx, ly, rot in [(W * .06, cy + 92, -30), (W * .16, cy + 84, 20), (W * .88, cy + 50, -50), (W * .95, cy + 40, 10), (W * .8, cy + 74, 60)]:
        g.append(f'<path transform="translate({lx:.0f} {ly:.0f}) rotate({rot})" d="M0,0C6,-13 24,-14 34,-4C24,6 8,8 0,0Z" fill="#1f6b55"/>')
    return "".join(g)


def scene_relay(W, H, rng, a, b):
    vx, vy = W * .5, H * .44
    g = ["<defs>" + vgrad("sk", (0, "#120806"), (.5, "#5a2410"), (1, "#1c0d08")) + radial("mg", "#ffe2a8", 1, .25, .55) + radial("fg", "#ffae42", .6, .4, .25) + "</defs>",
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/><circle cx="{vx}" cy="{vy}" r="230" fill="url(#fg)"/><circle cx="{vx}" cy="{vy - 4}" r="70" fill="url(#mg)"/>']
    g.append(f'<path d="M{vx - 8},{vy + 14}L{-40},{H}H{W + 40}L{vx + 8},{vy + 14}Z" fill="#2a120a"/>')
    n = 11
    z = [1.22 ** i * 26 for i in range(n)]
    for i, w in enumerate(z):                       # far gate -> near gate
        t = i / (n - 1)
        foot = vy + 14 + (w - 26) * .56
        g.append(torii(vx, round(foot, 1), w, mix("#ffb04d", "#3a120a", t ** .7), mix("#fff0c4", "#ffae42", t), 1 + t * 2))
        g.append(f'<path d="M{vx - w * .5:.0f},{foot:.0f}H{vx + w * .5:.0f}" stroke="#ffcf7a" stroke-opacity="{.5 - .3 * t:.2f}" stroke-width="{1 + t * 2:.1f}"/>')
    for k in range(4):                              # the baton: a light passed from gate to gate
        for sgn in (-1, 1):
            g.append(f'<g><circle r="16" fill="url(#mg)"/><circle r="3.4" fill="#fff6dc"/><animateTransform attributeName="transform" type="translate" additive="sum" dur="3.6s" begin="-{k * .9}s" repeatCount="indefinite" '
                     f'calcMode="spline" keySplines=".6 0 .9 .6" keyTimes="0;1" values="{vx + sgn * 3},{vy + 12};{vx + sgn * 150},{vy + 200}"/></g>')
    g.append(petals(rng, 9, 0, W, H * .8, ("#ffcf7a", "#ff9a3c"), (-60, 60), (.6, 1)))
    return "".join(g)


# -------------------------------------------------------------------- cards ---

PROJECTS = [
    # slug, title, status, tags, brush word, accent, light accent, description lines, scene, size
    ("runyx-client", "Runyx Client", "OUT NOW", "MINECRAFT CLIENT + LAUNCHER", "昇", "#f0652f", "#ffb877",
     ["A free Fabric client for Minecraft with 45+ modules,", "emotes, cosmetics and its own launcher."], scene_runyx, "hero"),
    ("emberlynx-launcher", "Emberlynx Launcher", "OPEN SOURCE", "RUST · TAURI · REACT", "発", "#8fa3ff", GOLD,
     ["Install, manage and launch every", "Emberlynx project in one place."], scene_launcher, "half"),
    ("crest-studios", "Crest Studios", "EARLY DEVELOPMENT", "RUST · SLINT", "映", "#ff8a5c", "#ffd3a8",
     ["Lightweight streaming and recording", "for Windows. Live preview works today."], scene_studios, "half"),
    ("moon-clips", "Moon Clips", "IN DEVELOPMENT", "RUST · WINDOWS", "瞬", "#5cc8ff", "#d6f3ff",
     ["Instant replay, clip library and", "editor for your best gaming moments."], scene_clips, "half"),
    ("emberlynx-group", "Emberlynx Group", "THE BRAND", "SOFTWARE · TECHNOLOGY", "瞳", "#ff6a1f", "#ffc59a",
     ["The name behind every project here.", "From first spark to real software."], scene_group, "half"),
    ("emberlynx-engine", "Emberlynx Engine", "PLANNED", "", "創", "#b49bff", "#e2d8ff",
     ["My own 2D / 3D", "game engine."], scene_engine, "third"),
    ("filenest", "FileNest", "PLANNED", "", "巣", "#4fd1a1", "#c8f7e4",
     ["An open-source", "file manager."], scene_filenest, "third"),
    ("relay", "RELAY", "PLANNED", "", "継", "#ffae42", "#ffe2a8",
     ["One launcher for", "all your PC games."], scene_relay, "third"),
]
SIZES = {"hero": (1200, 470), "hero-m": (600, 640), "half": (600, 440), "third": (400, 500)}
# phone tiles: slug -> what it is, in one or two words
TILE_TAGS = {"emberlynx-launcher": "LAUNCHER", "crest-studios": "STREAMING", "moon-clips": "GAME CLIPS", "emberlynx-group": "THE BRAND",
             "emberlynx-engine": "GAME ENGINE", "filenest": "FILE MANAGER", "relay": "PC LAUNCHER"}


def card(slug, title, status, tags, word, a, b, desc, scene, size) -> str:
    W, H = SIZES[size]
    rng = random.Random(slug)
    hero = size == "hero"
    s = [svg_open(W, H, f"{title} ({status.lower()}): {' '.join(desc)}", CSS), "<defs>",
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
         '<linearGradient id="scrim" x1="0" x2="1"><stop offset="0" stop-color="#070511" stop-opacity=".86"/><stop offset=".62" stop-color="#070511" stop-opacity=".35"/><stop offset="1" stop-color="#070511" stop-opacity="0"/></linearGradient>'
         if hero else vgrad("scrim", (0, "#06060f", 0), (.3, "#06060f", .72), (.55, "#06060f", .93), (1, "#06060f", .97)),
         f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{b}" stop-opacity=".75"/><stop offset=".5" stop-color="{a}" stop-opacity=".25"/><stop offset="1" stop-color="{a}" stop-opacity=".7"/></linearGradient>',
         '</defs><g clip-path="url(#card)">', scene(W, H, rng, a, b)]
    k = {"hero": 1.12, "hero-m": 1.12, "half": 1.0, "third": .98}[size]
    m = 60 if hero else (28 if size == "third" else 32)
    lh = 29 * k
    fs = 21 * k
    ts = {"hero": 92, "hero-m": 74, "half": 52, "third": 44}[size]
    if hero:
        s.append(f'<rect width="{W * .66:.0f}" height="{H}" fill="url(#scrim)"/>')
        ytitle = 232
    else:
        block = len(desc) * lh + ts + 22
        ytitle = H - 30 - len(desc) * lh - (16 if size == "hero-m" else 8)
        s.append(f'<rect y="{H - block - 92:.0f}" width="{W}" height="{block + 92:.0f}" fill="url(#scrim)"/>')
    # status chip
    chip, cw = text_path(status, m + 35, 0, 14.5 * k, "sans600", "#ffffff", ls=1.8)
    cy = 44 if hero else 24
    s.append(f'<rect x="{m}" y="{cy}" width="{cw + 54:.0f}" height="34" rx="17" fill="#070511" fill-opacity=".66" stroke="{a}" stroke-opacity=".8"/>'
             f'<circle{"" if status == "PLANNED" else " class=" + chr(34) + "dot" + chr(34)} cx="{m + 20}" cy="{cy + 17}" r="5" fill="{"none" if status == "PLANNED" else a}" stroke="{a}" stroke-width="1.8"/>'
             f'<g transform="translate(0 {cy + 17 + 5.2 * k:.1f})">{chip}</g>')
    # brush character
    if hero:
        s.append(brush(word, m + text_path(title, 0, 0, ts, "serif")[1] + 26, 230, 88, a, .9))
    else:
        bs = 60 if size != "hero-m" else 84
        s.append(brush(word, W - m - bs, ytitle - (50 if size == "third" else 0), bs, b, .92))
    tmax = W - 2 * m - (0 if hero else 0 if size == "third" else 74)
    _, tw = text_path(title, 0, 0, ts, "serif")
    ts = min(ts, ts * tmax / tw)
    s.append(text_path(title, m - 2, ytitle, ts, "serif", "#fffaf0")[0])
    y = ytitle + lh + {"hero": 24, "hero-m": 14}.get(size, 6)
    for i, line in enumerate(desc):
        s.append(text_path(line, m, y + i * lh, fs, "sans", "#e3e2f0")[0])
    if tags:
        if hero:
            s.append(text_path(tags, m + 2, ytitle - 96, 15, "sans600", b, ls=3.4)[0])
        else:
            s.append(text_path(tags, m + 1, ytitle - ts * .92, 14.5, "sans600", b, ls=2.6)[0])
    s.append(f'</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="url(#edge)" stroke-width="2"/></svg>')
    return "".join(s)


def tile(slug, title, status, tags, word, a, b, desc, scene, size) -> str:
    """Compact phone version: same scene, only name and category, large enough at 110-170 px."""
    half = size == "half"
    W, H = (320, 320) if half else (220, 262)
    rng = random.Random(slug)
    art = (f'<g transform="translate(-128 -4) scale(.75)">{scene(600, 440, rng, a, b)}</g>' if half
           else f'<g transform="scale(.55)">{scene(400, 500, rng, a, b)}</g>')
    m = 20 if half else 13
    s = [svg_open(W, H, f"{title} ({status.lower()})", CSS), "<defs>", f'<clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>',
         vgrad("scrim", (0, "#06060f", 0), (.45, "#06060f", .8), (1, "#06060f", .97)), '</defs><g clip-path="url(#card)">', art,
         f'<rect y="{H * .5:.0f}" width="{W}" height="{H * .5:.0f}" fill="url(#scrim)"/>']
    ts = 42 if half else 34
    ts = min(ts, ts * (W - 2 * m) / text_path(title, 0, 0, ts, "serif")[1])
    fs = 19.5 if half else 18
    s.append(text_path(title, m, H - (52 if half else 42), ts, "serif", "#fffaf0")[0])
    s.append(text_path(TILE_TAGS[slug], m + 1, H - (22 if half else 16), fs, "sans600", b, ls=.8)[0])
    s.append(f'<circle{"" if status == "PLANNED" else " class=" + chr(34) + "dot" + chr(34)} cx="{W - m - 8}" cy="{H - (29 if half else 22)}" r="{7 if half else 5.5}" fill="{"none" if status == "PLANNED" else a}" stroke="{a}" stroke-width="2.4"/>')
    s.append(f'</g><rect x="1.2" y="1.2" width="{W - 2.4}" height="{H - 2.4}" rx="19" fill="none" stroke="{a}" stroke-opacity=".6" stroke-width="2.4"/></svg>')
    return "".join(s)


def cards() -> dict:
    out = {}
    for p in PROJECTS:
        out[p[0]] = card(*p)
        if p[-1] == "hero":
            q = [*p[:-1], "hero-m"]
            q[7] = ["A free Fabric client for Minecraft with", "45+ modules, emotes, cosmetics and", "its own launcher."]
            out[p[0] + "-mobile"] = card(*q)
        else:
            out[p[0] + "-mobile"] = tile(*p)
    return out
