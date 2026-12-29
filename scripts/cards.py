"""Project cards. Each project owns one small scene; copy lives in PROJECTS."""
from __future__ import annotations

import json
import math
import random

from scenery import SCENE_CSS, brush, cumulus, mix, petals, radial, vgrad
from theme import ROOT, stars, svg_open, text_path

CSS = SCENE_CSS + """
@keyframes dot{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
@keyframes roll{to{transform:translateX(var(--roll))}}
.dot{animation:dot 2s ease-in-out infinite}
.bob{animation:bob 7s ease-in-out infinite;animation-delay:var(--o,0s)}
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


# -------------------------------------------------------------------- cards ---

PROJECTS = [
    # slug, title, status, tags, brush word, accent, light accent, description lines, scene, size
    ("runyx-client", "Runyx Client", "OUT NOW", "MINECRAFT CLIENT + LAUNCHER", "昇", "#f0652f", "#ffb877",
     ["A free Fabric client for Minecraft with 45+ modules,", "emotes, cosmetics and its own launcher."], scene_runyx, "hero"),
    ("moon-clips", "Moon Clips", "IN DEVELOPMENT", "RUST · WINDOWS", "瞬", "#5cc8ff", "#d6f3ff",
     ["Instant replay, clip library and", "editor for your best gaming moments."], scene_clips, "half"),
    ("emberlynx-group", "Emberlynx Group", "THE BRAND", "SOFTWARE · TECHNOLOGY", "瞳", "#ff6a1f", "#ffc59a",
     ["The name behind every project here.", "From first spark to real software."], scene_group, "half"),
]
SIZES = {"hero": (1200, 470), "tall": (600, 640), "half": (600, 440)}
# phone tiles: slug -> what it is, in one or two words
TILE_TAGS = {"moon-clips": "GAME CLIPS", "emberlynx-group": "THE BRAND"}


def card(slug, title, status, tags, word, a, b, desc, scene, size) -> str:
    W, H = SIZES[size]
    rng = random.Random(slug)
    hero = size == "hero"                              # text on the left, scene on the right
    s = [svg_open(W, H, f"{title} ({status.lower()}): {' '.join(desc)}", CSS), "<defs>",
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
         '<linearGradient id="scrim" x1="0" x2="1"><stop offset="0" stop-color="#070511" stop-opacity=".86"/><stop offset=".62" stop-color="#070511" stop-opacity=".35"/><stop offset="1" stop-color="#070511" stop-opacity="0"/></linearGradient>'
         if hero else vgrad("scrim", (0, "#06060f", 0), (.3, "#06060f", .72), (.55, "#06060f", .93), (1, "#06060f", .97)),
         f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{b}" stop-opacity=".75"/><stop offset=".5" stop-color="{a}" stop-opacity=".25"/><stop offset="1" stop-color="{a}" stop-opacity=".7"/></linearGradient>',
         '</defs><g clip-path="url(#card)">', scene(W, H, rng, a, b)]
    k = 1.0 if size == "half" else 1.12
    m = 60 if hero else 32
    lh = 29 * k
    fs = 21 * k
    ts = {"hero": 92, "tall": 74, "half": 52}[size]
    if hero:
        s.append(f'<rect width="{W * .66:.0f}" height="{H}" fill="url(#scrim)"/>')
        ytitle = 232
    else:
        block = len(desc) * lh + ts + 22
        ytitle = H - 30 - len(desc) * lh - (16 if size == "tall" else 8)
        s.append(f'<rect y="{H - block - 92:.0f}" width="{W}" height="{block + 92:.0f}" fill="url(#scrim)"/>')
    # status chip
    chip, cw = text_path(status, m + 35, 0, 14.5 * k, "sans600", "#ffffff", ls=1.8)
    cy = 44 if hero else 24
    s.append(f'<rect x="{m}" y="{cy}" width="{cw + 54:.0f}" height="34" rx="17" fill="#070511" fill-opacity=".66" stroke="{a}" stroke-opacity=".8"/>'
             f'<circle{"" if status == "PLANNED" else " class=" + chr(34) + "dot" + chr(34)} cx="{m + 20}" cy="{cy + 17}" r="5" fill="{"none" if status == "PLANNED" else a}" stroke="{a}" stroke-width="1.8"/>'
             f'<g transform="translate(0 {cy + 17 + 5.2 * k:.1f})">{chip}</g>')
    # brush character
    if hero:
        s.append(brush(word, m + text_path(title, 0, 0, ts, "serif")[1] + 26, ytitle - 2, 88, a, .9))
    else:
        bs = 60 if size != "tall" else 84
        s.append(brush(word, W - m - bs, ytitle, bs, b, .92))
    tmax = W - 2 * m - (0 if hero else 74)
    _, tw = text_path(title, 0, 0, ts, "serif")
    ts = min(ts, ts * tmax / tw)
    s.append(text_path(title, m - 2, ytitle, ts, "serif", "#fffaf0")[0])
    y = ytitle + lh + {"hero": 24, "tall": 14}.get(size, 6)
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
    """Compact phone version: same scene, only name and category, large enough at about 170 px."""
    W = H = 320
    m = 20
    rng = random.Random(slug)
    s = [svg_open(W, H, f"{title} ({status.lower()})", CSS), "<defs>", f'<clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>',
         vgrad("scrim", (0, "#06060f", 0), (.45, "#06060f", .8), (1, "#06060f", .97)), '</defs><g clip-path="url(#card)">',
         f'<g transform="translate(-128 -4) scale(.75)">{scene(600, 440, rng, a, b)}</g>', f'<rect y="{H // 2}" width="{W}" height="{H // 2}" fill="url(#scrim)"/>']
    ts = min(42, 42 * (W - 2 * m) / text_path(title, 0, 0, 42, "serif")[1])
    s.append(text_path(title, m, H - 52, ts, "serif", "#fffaf0")[0] + text_path(TILE_TAGS[slug], m + 1, H - 22, 19.5, "sans600", b, ls=.8)[0])
    s.append(f'<circle class="dot" cx="{W - m - 8}" cy="{H - 29}" r="7" fill="{a}"/>')
    s.append(f'</g><rect x="1.2" y="1.2" width="{W - 2.4}" height="{H - 2.4}" rx="19" fill="none" stroke="{a}" stroke-opacity=".6" stroke-width="2.4"/></svg>')
    return "".join(s)


def cards() -> dict:
    out = {}
    for p in PROJECTS:
        out[p[0]] = card(*p)
        if p[-1] == "hero":
            q = [*p[:-1], "tall"]
            q[7] = ["A free Fabric client for Minecraft with", "45+ modules, emotes, cosmetics and", "its own launcher."]
            out[p[0] + "-mobile"] = card(*q)
        else:
            out[p[0] + "-mobile"] = tile(*p)
    return out
