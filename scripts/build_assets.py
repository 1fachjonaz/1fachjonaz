"""Builds the static, hand-tuned artwork of the profile README.

    python scripts/build_assets.py

Edit PROJECTS / TYPING_LINES below and re-run to regenerate the SVGs.
(Needs `pip install fonttools brotli` for text measurement.)
"""
from __future__ import annotations

import math
import random

from theme import (text_path, CJK, GOLD, INK, MIST, MOON, NAVY, NAVY_DEEP, ROOT, SANS, SERIF, SILVER,
                   crescent, fireflies, glow_filter, moon_grad, ridge, sparkle, stars, svg_open,
                   write)

USER = "1fachJonaz_"
ASSETS = ROOT / "assets"

TYPING_LINES = [
    "Founder of Mooncrest Group.",
    "Minecraft clients, launchers and desktop tools.",
    "Next up: MLBClient Next Generation.",
    "Create Beyond Limits.",
]

# ---------------------------------------------------------------- header ----

def header() -> str:
    W, H = 1200, 440
    rng = random.Random(7)
    css = """
@keyframes shoot{0%,86%{transform:translate(0,0);opacity:0}88%{opacity:1}96%{opacity:0}100%{transform:translate(520px,210px);opacity:0}}
@keyframes fall{0%{transform:translate(0,-30px) rotate(0deg);opacity:0}8%{opacity:.9}92%{opacity:.8}100%{transform:translate(var(--dx),470px) rotate(var(--r));opacity:0}}
@keyframes shimmer{0%,100%{opacity:.15}50%{opacity:.75}}
@keyframes halo{0%,100%{opacity:.45;transform:scale(1)}50%{opacity:.8;transform:scale(1.04)}}
.shoot{animation:shoot 11s linear infinite}
.petal{animation:fall var(--d) linear infinite;animation-delay:var(--o)}
.sh{animation:shimmer var(--d,3s) ease-in-out infinite;animation-delay:var(--o,0s)}
.halo{transform-box:fill-box;transform-origin:center;animation:halo 8s ease-in-out infinite}
.cloud{animation:drift 38s ease-in-out infinite alternate}
.jp{font:400 17px/1 """ + CJK + """;fill:#c9d2e6;opacity:.55}
"""
    s = [svg_open(W, H, f"{USER} — Mooncrest Group", css)]
    s.append("<defs>")
    s.append(moon_grad())
    s.append(f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{NAVY_DEEP}"/><stop offset=".45" stop-color="#0f1430"/>'
             f'<stop offset=".72" stop-color="#231f4d"/><stop offset=".8" stop-color="#3b2b5e"/></linearGradient>')
    s.append('<radialGradient id="moonGlow"><stop offset="0" stop-color="#f6ecd2" stop-opacity=".55"/>'
             '<stop offset=".35" stop-color="#9aa7e0" stop-opacity=".18"/><stop offset="1" stop-color="#9aa7e0" stop-opacity="0"/></radialGradient>')
    s.append('<radialGradient id="horizon" cx=".5" cy="1" r=".7"><stop offset="0" stop-color="#8a5fc7" stop-opacity=".45"/>'
             '<stop offset="1" stop-color="#8a5fc7" stop-opacity="0"/></radialGradient>')
    s.append(f'<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1a3f"/>'
             f'<stop offset="1" stop-color="{NAVY_DEEP}"/></linearGradient>')
    s.append(f'<linearGradient id="titleGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/>'
             f'<stop offset="1" stop-color="{SILVER}"/></linearGradient>')
    s.append('<linearGradient id="shootG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#fff"/></linearGradient>')
    s.append(f'<linearGradient id="goldLine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GOLD}"/>'
             f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>')
    s.append(glow_filter("glow", 2.4))
    s.append(glow_filter("softGlow", 9))
    s.append('<filter id="blur8"><feGaussianBlur stdDeviation="8"/></filter>')
    s.append(f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="26"/></clipPath>')
    s.append("</defs>")
    s.append('<g clip-path="url(#frame)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    s.append(f'<rect y="150" width="{W}" height="220" fill="url(#horizon)"/>')
    s.append(stars(rng, 170, 0, 0, W, 300, twinkle=.5))
    for i in range(6):
        s.append(sparkle(rng.uniform(60, 1150), rng.uniform(20, 200), rng.uniform(4, 7), d=rng.uniform(3, 6), o=rng.uniform(0, 5)))

    # shooting star
    s.append('<g class="shoot"><line x1="150" y1="40" x2="260" y2="84" stroke="url(#shootG)" stroke-width="1.6" stroke-linecap="round"/></g>')

    # moon
    mx, my, mr = 965, 118, 62
    s.append(f'<circle class="halo" cx="{mx}" cy="{my}" r="{mr * 3.4}" fill="url(#moonGlow)"/>')
    s.append(f'<circle cx="{mx}" cy="{my}" r="{mr * 1.18}" fill="none" stroke="#f6ecd2" stroke-opacity=".12"/>')
    s.append(f'<g filter="url(#glow)">{crescent(mx, my, mr, "mc")}</g>')

    # wispy clouds
    s.append('<g class="cloud" filter="url(#blur8)" opacity=".38">')
    for cx, cy, rx, ry in [(820, 190, 210, 9), (1080, 160, 150, 7), (330, 120, 230, 8), (600, 215, 260, 10)]:
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#8f86c9"/>')
    s.append("</g>")

    # mountains (far -> near)
    s.append(f'<path d="{ridge(random.Random(3), 262, 70, W, 360)}" fill="#2a2a5c" opacity=".85"/>')
    s.append(f'<path d="{ridge(random.Random(11), 298, 52, W, 360)}" fill="#1a1b42"/>')
    s.append(f'<path d="{ridge(random.Random(5), 330, 34, W, 360, jag=.6)}" fill="#0f1029"/>')

    # pagoda silhouette on the near ridge
    px, py = 628, 318
    pag = [f'<rect x="{px - 3}" y="{py - 92}" width="6" height="18" fill="#0b0c22"/>']
    for k, (wid, y) in enumerate([(52, py - 74), (66, py - 52), (80, py - 28)]):
        pag.append(f'<path d="M{px - wid / 2 - 10},{y + 4} Q{px},{y - 12} {px + wid / 2 + 10},{y + 4} L{px + wid / 2 - 6},{y + 4} '
                   f'L{px + wid / 2 - 6},{y + 20} L{px - wid / 2 + 6},{y + 20} L{px - wid / 2 + 6},{y + 4}Z" fill="#0b0c22"/>')
        pag.append(f'<rect class="tw" style="--d:{4 + k}s" x="{px - 4}" y="{y + 9}" width="8" height="7" fill="{GOLD}" opacity=".7"/>')
    s.append("".join(pag))

    # lake
    s.append(f'<rect y="352" width="{W}" height="{H - 352}" fill="url(#water)"/>')
    s.append(f'<line x1="0" y1="352.5" x2="{W}" y2="352.5" stroke="#8a7fd0" stroke-opacity=".25"/>')
    # moon reflection shimmer
    for i in range(11):
        y = 362 + i * 7
        w = 70 - i * 4.5 + rng.uniform(-6, 6)
        s.append(f'<rect class="sh" style="--d:{rng.uniform(2, 4):.1f}s;--o:-{rng.uniform(0, 3):.1f}s" '
                 f'x="{mx - w / 2 + rng.uniform(-6, 6):.1f}" y="{y}" width="{w:.1f}" height="1.6" rx=".8" fill="#f6ecd2"/>')

    # torii gate standing in the water
    tx, ty, tw_ = 840, 352, 92

    def torii(flip: bool) -> str:
        sgn = -1 if flip else 1
        def Y(v):
            return ty + sgn * v
        g = [
            f'<rect x="{tx - tw_ / 2 + 12}" y="{min(Y(0), Y(-92))}" width="7" height="92" fill="#120d24"/>',
            f'<rect x="{tx + tw_ / 2 - 19}" y="{min(Y(0), Y(-92))}" width="7" height="92" fill="#120d24"/>',
            f'<rect x="{tx - tw_ / 2 + 4}" y="{min(Y(-70), Y(-64))}" width="{tw_ - 8}" height="6" fill="#120d24"/>',
            f'<path d="M{tx - tw_ / 2 - 8},{Y(-94)} Q{tx},{Y(-86)} {tx + tw_ / 2 + 8},{Y(-94)} L{tx + tw_ / 2 + 4},{Y(-84)} '
            f'Q{tx},{Y(-78)} {tx - tw_ / 2 - 4},{Y(-84)}Z" fill="#120d24"/>',
        ]
        return "".join(g)
    s.append(torii(False))
    s.append(f'<g opacity=".28">{torii(True)}</g>')

    s.append(fireflies(rng, 16, 180, 300, 1150, 350, "#f3d9a0"))

    # falling sakura petals
    for i in range(9):
        x = rng.uniform(40, 1180)
        s.append(f'<g class="petal" style="--d:{rng.uniform(13, 21):.1f}s;--o:-{rng.uniform(0, 20):.1f}s;'
                 f'--dx:{rng.uniform(-160, -40):.0f}px;--r:{rng.choice([-1, 1]) * rng.uniform(200, 520):.0f}deg">'
                 f'<path transform="translate({x:.0f},0) scale({rng.uniform(.8, 1.3):.2f})" '
                 f'd="M0,0 C3,-5 10,-6 12,-1 C10,4 4,5 0,0Z" fill="#f4b9cf" opacity=".85"/></g>')

    # typography
    s.append(text_path("MOONCREST GROUP · FOUNDER", 86, 128, 15, "sans600", "#c9d2e6", ls=6.5)[0])
    title, tw = text_path(USER, 80, 226, 104, "serif", "url(#titleGrad)", ls=1, extra=' filter="url(#glow)"')
    s.append(title)
    s.append(f'<rect x="86" y="252" width="{min(tw, 470):.0f}" height="2" fill="url(#goldLine)"/>')
    s.append(text_path("CREATE BEYOND LIMITS.", 86, 286, 15, "sans600", GOLD, ls=5)[0])
    # vertical japanese line
    for i, ch in enumerate("月の下で創る"):
        s.append(f'<text class="jp" x="1150" y="{70 + i * 24}" text-anchor="middle">{ch}</text>')
    s.append("</g>")
    s.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="none" stroke="#9aa7e0" stroke-opacity=".18"/>')
    s.append("</svg>")
    return "".join(s)


# ---------------------------------------------------------------- typing ----

def typing() -> str:
    W, H, size = 760, 64, 28
    type_ms, erase_ms, hold, gap = 62, 26, 2300, 450
    segs = []
    for line in TYPING_LINES:
        widths = [text_path(line[:i], 0, 0, size, "sans")[1] if i else 0 for i in range(len(line) + 1)]
        dur = len(line) * type_ms + hold + len(line) * erase_ms + gap
        segs.append((line, widths, dur))
    total = sum(d for _, _, d in segs)
    css = f"""
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
.cur{{animation:blink 1s step-end infinite}}
"""
    s = [svg_open(W, H, " · ".join(TYPING_LINES), css)]
    t0 = 0
    for idx, (line, widths, dur) in enumerate(segs):
        x0 = (W - widths[-1]) / 2
        pts = [(0, 0)]
        t = t0
        for i in range(1, len(line) + 1):
            t += type_ms
            pts.append((t, widths[i]))
        t += hold
        for i in range(len(line) - 1, -1, -1):
            t += erase_ms
            pts.append((t, widths[i]))
        if t0 > 0:
            pts.insert(1, (t0, 0))
        times = [p[0] / total for p in pts]
        times[0] = 0
        vals = [p[1] for p in pts]
        kt = ";".join(f"{min(v, 1):.5f}" for v in times)
        wv = ";".join(f"{v:.1f}" for v in vals)
        xv = ";".join(f"{x0 + v + 3:.1f}" for v in vals)
        vis = ";".join("1" if (t0 / total) <= tt < ((t0 + dur - gap) / total) else "0" for tt in times)
        cid = f"c{idx}"
        s.append(f'<clipPath id="{cid}"><rect x="{x0:.1f}" y="0" width="0" height="{H}">'
                 f'<animate attributeName="width" dur="{total}ms" repeatCount="indefinite" calcMode="discrete" '
                 f'keyTimes="{kt}" values="{wv}"/></rect></clipPath>')
        s.append(f'<g clip-path="url(#{cid})">' + text_path(line, x0, 42, size, "sans", SILVER)[0] + '</g>')
        s.append(f'<g class="cur"><rect x="{x0:.1f}" y="17" width="2.5" height="32" fill="{GOLD}" opacity="0">'
                 f'<animate attributeName="x" dur="{total}ms" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{xv}"/>'
                 f'<animate attributeName="opacity" dur="{total}ms" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vis}"/>'
                 f'</rect></g>')
        t0 += dur
    s.append("</svg>")
    return "".join(s)


# ------------------------------------------------------- section headers ----

def section(title: str, kanji: str) -> str:
    W, H = 900, 104
    css = f"""
.k{{font:400 15px/1 {CJK};fill:{GOLD};letter-spacing:9px}}
"""
    s = [svg_open(W, H, title, css)]
    hp, tw = text_path(title, W / 2, 80, 44, "serif", MOON, anchor="middle")
    s.append(f'<defs><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{SILVER}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{SILVER}" stop-opacity=".55"/></linearGradient>'
             f'<linearGradient id="r" x1="1" x2="0"><stop offset="0" stop-color="{SILVER}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{SILVER}" stop-opacity=".55"/></linearGradient></defs>')
    s.append(f'<text class="k" x="{W / 2 + 4.5}" y="30" text-anchor="middle">{kanji}</text>')
    s.append(hp)
    gap = tw / 2 + 34
    s.append(f'<rect x="{W / 2 - gap - 230:.0f}" y="64" width="230" height="1" fill="url(#l)"/>')
    s.append(f'<rect x="{W / 2 + gap:.0f}" y="64" width="230" height="1" fill="url(#r)"/>')
    s.append(sparkle(W / 2 - gap - 8, 64.5, 5, GOLD, d=3.5))
    s.append(sparkle(W / 2 + gap + 8, 64.5, 5, GOLD, d=3.5, o=1.7))
    s.append("</svg>")
    return "".join(s)


# ------------------------------------------------------------- projects ----

def art_group(a, b, rng):
    cx, cy = 925, 145
    g = [f'<circle class="breathe" cx="{cx}" cy="{cy}" r="150" fill="url(#halo)"/>']
    for k, (rx, ry, rot, d) in enumerate([(190, 52, -16, 26), (150, 38, -16, 18)]):
        path = (f"M{cx - rx},{cy} a{rx},{ry} 0 1,0 {rx * 2},0 a{rx},{ry} 0 1,0 {-rx * 2},0")
        g.append(f'<g transform="rotate({rot} {cx} {cy})"><path d="{path}" fill="none" stroke="{SILVER}" stroke-opacity="{.22 - k * .06}"/>'
                 f'<circle r="{4 - k}" fill="{GOLD}" filter="url(#glow)"><animateMotion dur="{d}s" repeatCount="indefinite" path="{path}"/></circle></g>')
    g.append(f'<g filter="url(#glow)">{crescent(cx, cy - 10, 78, "gm")}</g>')
    g.append(f'<rect x="{cx - 70}" y="{cy + 92}" width="140" height="6" rx="3" fill="{GOLD}"/>')
    return "".join(g)


def art_launcher(a, b, rng):
    x, y, w, h = 730, 52, 380, 200
    g = [f'<circle class="breathe" cx="920" cy="150" r="160" fill="url(#halo)"/>',
         f'<g class="floaty"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0c1124" stroke="{SILVER}" stroke-opacity=".28"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="14" fill="#141a33"/>',
         f'<rect x="{x}" y="{y + 16}" width="{w}" height="10" fill="#141a33"/>']
    for i, c in enumerate(["#ff6b8a", GOLD, "#7fd1a8"]):
        g.append(f'<circle cx="{x + 18 + i * 14}" cy="{y + 13}" r="4" fill="{c}" opacity=".7"/>')
    g.append(f'<rect x="{x + 12}" y="{y + 38}" width="62" height="{h - 50}" rx="8" fill="#10162d"/>')
    g.append(crescent(x + 43, y + 70, 15, "lm"))
    for i in range(3):
        g.append(f'<rect x="{x + 43 - 16}" y="{y + 104 + i * 18}" width="32" height="5" rx="2.5" fill="{SILVER}" opacity=".18"/>')
    for i, (col, op) in enumerate([(a, .55), (GOLD, .35), ("#8fa3ff", .35)]):
        tx = x + 88 + i * 94
        g.append(f'<rect x="{tx}" y="{y + 38}" width="84" height="104" rx="9" fill="{col}" opacity="{op * .45}"/>')
        g.append(f'<rect x="{tx}" y="{y + 38}" width="84" height="104" rx="9" fill="none" stroke="{col}" stroke-opacity="{op}"/>')
    g.append(f'<rect x="{x + 88}" y="{y + 160}" width="276" height="6" rx="3" fill="{SILVER}" opacity=".12"/>')
    g.append(f'<rect class="prog" x="{x + 88}" y="{y + 160}" width="276" height="6" rx="3" fill="{GOLD}"/>')
    g.append("</g>")
    return "".join(g)


def art_mlb(a, b, rng):
    g = [f'<circle class="breathe" cx="925" cy="125" r="150" fill="url(#halo)"/>']
    # skyline
    x = 650
    while x < 1180:
        bw = rng.uniform(26, 52)
        bh = rng.uniform(40, 120)
        g.append(f'<rect x="{x:.0f}" y="{300 - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="#160c1f"/>')
        for wy in range(int(300 - bh + 10), 292, 12):
            for wx in range(int(x + 6), int(x + bw - 6), 10):
                if rng.random() < .22:
                    g.append(f'<rect class="tw" style="--d:{rng.uniform(3, 7):.1f}s;--o:-{rng.uniform(0, 6):.1f}s" '
                             f'x="{wx}" y="{wy}" width="4" height="5" fill="{rng.choice([a, a, MOON])}" opacity=".8"/>')
        x += bw + rng.uniform(3, 10)
    # logo
    g.append(f'<g filter="url(#glow)" transform="translate(845 42) scale(5)"><path fill="{a}" '
             'd="M4 26V6.5c0-.9 1.1-1.3 1.7-.6L13 14.5l3-3.5 3 3.5 7.3-8.6c.6-.7 1.7-.3 1.7.6V26h-5.5V15.8L19 20.6l-3-3.5-3 3.5-3.5-4.8V26z"/></g>')
    for i in range(10):
        g.append(f'<g class="petal" style="--d:{rng.uniform(9, 15):.1f}s;--o:-{rng.uniform(0, 14):.1f}s;'
                 f'--dx:{rng.uniform(-120, -30):.0f}px;--r:{rng.choice([-1, 1]) * rng.uniform(220, 480):.0f}deg">'
                 f'<path transform="translate({rng.uniform(560, 1190):.0f},-10) scale({rng.uniform(.9, 1.5):.2f})" '
                 f'd="M0,0 C3,-5 10,-6 12,-1 C10,4 4,5 0,0Z" fill="#ffc2d6"/></g>')
    return "".join(g)


def art_crest(a, b, rng):
    cx, cy = 920, 148
    g = [f'<circle class="breathe" cx="{cx}" cy="{cy}" r="125" fill="url(#corona)"/>',
         f'<circle cx="{cx}" cy="{cy}" r="82" fill="#05070f"/>',
         f'<circle cx="{cx}" cy="{cy}" r="82" fill="none" stroke="{b}" stroke-opacity=".9" stroke-width="1.5" filter="url(#glow)"/>',
         f'<g filter="url(#glow)">{crescent(cx, cy, 82, "cm", cut_dx=.1, cut_dy=-.06, bg_cut_r=.96, fill=b)}</g>',
         f'<circle class="spin" style="--d:90s" cx="{cx}" cy="{cy}" r="108" fill="none" stroke="{b}" stroke-opacity=".25" stroke-dasharray="2 9"/>']
    for i in range(11):
        sx, sy = rng.uniform(680, 1170), rng.uniform(40, 270)
        if math.hypot(sx - cx, sy - cy) < 130:
            continue
        sz = rng.uniform(7, 15)
        g.append(f'<g class="floaty" style="animation-delay:-{rng.uniform(0, 7):.1f}s">'
                 f'<rect x="{sx:.0f}" y="{sy:.0f}" width="{sz:.0f}" height="{sz:.0f}" fill="{b}" opacity="{rng.uniform(.15, .45):.2f}" '
                 f'transform="rotate({rng.choice([0, 45])} {sx + sz / 2:.0f} {sy + sz / 2:.0f})"/></g>')
    return "".join(g)


def art_ai(a, b, rng):
    nodes = []
    while len(nodes) < 15:
        p = (rng.uniform(690, 1150), rng.uniform(45, 260))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 62 for q in nodes):
            nodes.append(p)
    nodes.append((920, 150))
    g = ['<circle class="breathe" cx="920" cy="150" r="150" fill="url(#halo)"/>']
    edges = set()
    for i, p in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: math.hypot(p[0] - nodes[j][0], p[1] - nodes[j][1]))[1:4]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    for k, (i, j) in enumerate(sorted(edges)):
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        g.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{a}" stroke-opacity=".22"/>')
        if k % 3 == 0:
            g.append(f'<circle r="2.2" fill="{b}" filter="url(#glow)"><animateMotion dur="{rng.uniform(2.5, 5):.1f}s" '
                     f'begin="-{rng.uniform(0, 4):.1f}s" repeatCount="indefinite" path="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/></circle>')
    for x, y in nodes[:-1]:
        g.append(f'<circle class="tw" style="--d:{rng.uniform(3, 6):.1f}s;--o:-{rng.uniform(0, 5):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(3, 5):.1f}" fill="{a}"/>')
    g.append(f'<circle cx="920" cy="150" r="13" fill="{b}" filter="url(#glow)"/>')
    g.append(f'<circle class="spin" style="--d:24s" cx="920" cy="150" r="30" fill="none" stroke="{b}" stroke-opacity=".5" stroke-dasharray="4 6"/>')
    return "".join(g)


def art_engine(a, b, rng):
    vx, vy = 920, 175
    g = [f'<circle class="breathe" cx="{vx}" cy="120" r="150" fill="url(#halo)"/>', '<g mask="url(#fade)">']
    for i in range(-11, 12):
        g.append(f'<line x1="{vx}" y1="{vy}" x2="{vx + i * 70}" y2="300" stroke="{a}" stroke-opacity=".35"/>')
    yy = vy + 4
    step = 4
    while yy < 300:
        g.append(f'<line x1="600" y1="{yy:.1f}" x2="1200" y2="{yy:.1f}" stroke="{a}" stroke-opacity=".35"/>')
        step *= 1.35
        yy += step
    g.append("</g>")
    cx, cy, r = vx, 92, 46
    pts = {k: (cx + r * math.cos(math.radians(30 + 60 * k)), cy + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)}
    hexp = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts.values())
    cube = [f'<polygon points="{hexp}" fill="{a}" fill-opacity=".08" stroke="{b}" stroke-width="1.6"/>']
    for k in (1, 3, 5):
        cube.append(f'<line x1="{cx}" y1="{cy}" x2="{pts[k][0]:.1f}" y2="{pts[k][1]:.1f}" stroke="{b}" stroke-width="1.6"/>')
    g.append(f'<g class="floaty" filter="url(#glow)">{"".join(cube)}</g>')
    g.append(f'<ellipse class="breathe" cx="{cx}" cy="{vy - 2}" rx="40" ry="6" fill="{a}" opacity=".35"/>')
    return "".join(g)


def art_studios(a, b, rng):
    cx, cy = 905, 140
    g = [f'<circle class="breathe" cx="{cx}" cy="{cy}" r="150" fill="url(#halo)"/>']
    for r, op in [(100, .25), (80, .4), (58, .55), (36, .7)]:
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a}" stroke-opacity="{op}" stroke-width="1.4"/>')
    blades = []
    for k in range(6):
        ang = math.radians(k * 60)
        x1, y1 = cx + 36 * math.cos(ang), cy + 36 * math.sin(ang)
        x2, y2 = cx + 58 * math.cos(ang + 1.1), cy + 58 * math.sin(ang + 1.1)
        blades.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{b}" stroke-opacity=".7" stroke-width="1.4"/>')
    g.append(f'<g class="spin" style="--d:40s">{"".join(blades)}<circle cx="{cx}" cy="{cy}" r="58" fill="none"/></g>')
    g.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{b}" opacity=".85" filter="url(#glow)"/>')
    g.append(f'<g class="rec"><circle cx="1088" cy="58" r="7" fill="#ff4d5e" filter="url(#glow)"/></g>' +
             text_path("REC", 1102, 63, 14, "sans600", "#ff9aa5", ls=3)[0])
    for i in range(18):
        x = 1010 + i * 8
        h = rng.uniform(10, 46)
        g.append(f'<rect class="eq" style="--o:-{rng.uniform(0, 1.2):.2f}s;--d:{rng.uniform(.8, 1.4):.2f}s" x="{x}" y="{262 - h:.0f}" '
                 f'width="4" height="{h:.0f}" rx="2" fill="{a}" opacity=".7"/>')
    return "".join(g)


def art_filenest(a, b, rng):
    cx = 925
    g = [f'<circle class="breathe" cx="{cx}" cy="150" r="150" fill="url(#halo)"/>']
    for i in range(9):
        sp = 120 + i * 6
        g.append(f'<path d="M{cx - sp},{205 + rng.uniform(-6, 6):.0f} Q{cx},{300 + rng.uniform(-10, 10):.0f} {cx + sp},{205 + rng.uniform(-6, 6):.0f}" '
                 f'fill="none" stroke="{a}" stroke-opacity="{rng.uniform(.25, .55):.2f}" stroke-width="{rng.uniform(1.2, 2.4):.1f}"/>')

    def folder(x, y, w, col, op):
        h = w * .7
        return (f'<path d="M{x},{y + 8} q0,-8 8,-8 h{w * .32} l8,9 h{w * .68 - 16} q8,0 8,8 v{h - 9} q0,8 -8,8 h{-w + 0} q-8,0 -8,-8z" '
                f'fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-opacity=".9"/>')
    for k, (dx, dy, w, op, d) in enumerate([(-112, 120, 92, .18, 0), (16, 98, 104, .24, 1.6), (-46, 52, 110, .32, 3.2)]):
        g.append(f'<g class="floaty" style="animation-delay:-{d}s" filter="url(#glow)">{folder(cx + dx, dy, w, b if k == 2 else a, op)}</g>')
    for i in range(5):
        g.append(sparkle(rng.uniform(720, 1140), rng.uniform(40, 200), rng.uniform(4, 7), b, d=rng.uniform(3, 5), o=rng.uniform(0, 4)))
    return "".join(g)


def art_relay(a, b, rng):
    cy = 150
    g = [f'<circle class="breathe" cx="920" cy="{cy}" r="150" fill="url(#halo)"/>']
    for i in range(12):
        y = rng.uniform(50, 260)
        ln = rng.uniform(120, 300)
        g.append(f'<line class="trail" style="--d:{rng.uniform(1.4, 3):.1f}s;--o:-{rng.uniform(0, 3):.1f}s" x1="640" y1="{y:.0f}" x2="1190" y2="{y:.0f}" '
                 f'stroke="{rng.choice([a, b, MOON])}" stroke-opacity="{rng.uniform(.2, .55):.2f}" stroke-width="{rng.uniform(1, 2.2):.1f}" '
                 f'stroke-linecap="round" stroke-dasharray="{ln:.0f} 900"/>')
    for k in range(4):
        x = 820 + k * 52
        g.append(f'<path class="chev" style="--o:-{(3 - k) * .35:.2f}s" d="M{x},{cy - 52} L{x + 46},{cy} L{x},{cy + 52}" '
                 f'fill="none" stroke="{b if k == 3 else a}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>')
    return "".join(g)


PROJECTS = [
    # slug, title, kicker, japanese subtitle, watermark kanji, accent, accent-2, tint, art
    ("mooncrest-group", "MoonCrest Group", "UMBRELLA BRAND", "月の紋章 · Create Beyond Limits", "月", SILVER, GOLD, "#141a33", art_group),
    ("mooncrest-launcher", "Mooncrest Launcher", "DESKTOP LAUNCHER · OPEN SOURCE", "発射台", "発", "#8fa3ff", GOLD, "#121735", art_launcher),
    ("mlbclient", "MLBClient", "MINECRAFT CLIENT · NEXT GENERATION", "次世代", "桜", "#ff5c9c", "#ffc2d6", "#1d0f22", art_mlb),
    ("crestclient", "CrestClient", "MINECRAFT CLIENT", "三日月", "蝕", "#9fb6e8", "#dfe8ff", "#0e1426", art_crest),
    ("mooncrest-ai", "MoonCrest AI", "ARTIFICIAL INTELLIGENCE", "人工知能", "知", "#46d7e6", "#c9fbff", "#081a22", art_ai),
    ("mooncrest-engine", "MoonCrest Engine", "2D / 3D GAME ENGINE", "ゲームエンジン", "創", "#9b7dff", "#e2d8ff", "#140f2c", art_engine),
    ("crest-studios", "Crest Studios", "CREATIVE STUDIO", "映像工房", "映", "#ff8a5c", "#ffd3a8", "#1f0f12", art_studios),
    ("filenest", "FileNest", "FILE MANAGER · OPEN SOURCE", "ファイルの巣", "巣", "#4fd1a1", "#c8f7e4", "#08191a", art_filenest),
    ("relay", "RELAY", "UNIVERSAL PC GAME LAUNCHER", "繋ぐ", "繋", "#ffae42", "#ffe2a8", "#1e140a", art_relay),
]


def banner(n: int, total: int, slug, title, kicker, jp, kanji, a, b, tint, art) -> str:
    W, H = 1200, 300
    rng = random.Random(slug)
    css = f"""
@keyframes prog{{0%{{transform:scaleX(.1)}}70%,100%{{transform:scaleX(1)}}}}
@keyframes fall{{0%{{transform:translate(0,0) rotate(0deg);opacity:0}}10%{{opacity:.9}}90%{{opacity:.8}}100%{{transform:translate(var(--dx),330px) rotate(var(--r));opacity:0}}}}
@keyframes rec{{0%,55%{{opacity:1}}56%,100%{{opacity:.15}}}}
@keyframes eq{{0%,100%{{transform:scaleY(.35)}}50%{{transform:scaleY(1)}}}}
@keyframes trail{{from{{stroke-dashoffset:900}}to{{stroke-dashoffset:-600}}}}
@keyframes chev{{0%,100%{{opacity:.25}}40%{{opacity:1}}}}
.prog{{transform-box:fill-box;transform-origin:left;animation:prog 4.5s cubic-bezier(.6,0,.2,1) infinite}}
.petal{{animation:fall var(--d) linear infinite;animation-delay:var(--o)}}
.rec{{animation:rec 1.6s steps(1) infinite}}
.eq{{transform-box:fill-box;transform-origin:bottom;animation:eq var(--d) ease-in-out infinite;animation-delay:var(--o)}}
.trail{{animation:trail var(--d) linear infinite;animation-delay:var(--o)}}
.chev{{animation:chev 1.4s ease-in-out infinite;animation-delay:var(--o)}}
.jpn{{font:400 19px/1 {CJK};fill:{b};opacity:.8;letter-spacing:5px}}
.wm{{font:400 250px/1 {CJK};fill:{a};opacity:.055}}
"""
    s = [svg_open(W, H, f"{title} — {kicker.title()}", css)]
    s.append("<defs>" + moon_grad() + glow_filter("glow", 3) +
             f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/>'
             f'<stop offset=".55" stop-color="{NAVY}"/><stop offset="1" stop-color="{tint}"/></linearGradient>'
             f'<radialGradient id="halo"><stop offset="0" stop-color="{a}" stop-opacity=".32"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
             f'<radialGradient id="corona"><stop offset=".6" stop-color="{b}" stop-opacity=".45"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SILVER}" stop-opacity=".16"/>'
             f'<stop offset="1" stop-color="{a}" stop-opacity=".55"/></linearGradient>'
             f'<linearGradient id="fadeG" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
             f'<mask id="fade"><rect width="{W}" height="{H}" fill="url(#fadeG)"/></mask>'
             f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>')
    s.append('<g clip-path="url(#card)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    s.append(stars(rng, 70, 0, 0, W, H, color=SILVER, rmax=1.3, twinkle=.35))
    s.append(f'<text class="wm" x="1170" y="262" text-anchor="end">{kanji}</text>')
    s.append(art(a, b, rng))
    s.append(text_path(f"{n:02d} / {total:02d}", 72, 82, 14, "sans600", MIST, ls=3)[0])
    s.append(f'<rect x="150" y="76" width="26" height="1.5" fill="{MIST}" opacity=".6"/>')
    s.append(text_path(kicker, 190, 82, 14, "sans600", a, ls=4.5)[0])
    tsize = min(78, 78 * 540 / text_path(title, 0, 0, 78, "serif")[1])
    s.append(text_path(title, 68, 172, tsize, "serif", MOON)[0])
    s.append(f'<rect x="72" y="198" width="56" height="3" rx="1.5" fill="{a}"/>')
    s.append(f'<text class="jpn" x="72" y="240">{jp}</text>')
    s.append("</g>")
    s.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="24" fill="none" stroke="url(#edge)" stroke-width="1.5"/>')
    s.append("</svg>")
    return "".join(s)


# --------------------------------------------------------------- footer ----

def footer() -> str:
    W, H = 1200, 230
    rng = random.Random(42)
    css = f"""
@keyframes rise2{{0%,100%{{transform:translateY(4px)}}50%{{transform:translateY(-4px)}}}}
.moon{{animation:rise2 9s ease-in-out infinite}}
"""
    s = [svg_open(W, H, "Mooncrest Group — Create Beyond Limits.", css)]
    s.append("<defs>" + moon_grad() + glow_filter("glow", 3) +
             f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY_DEEP}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="#121633"/><stop offset="1" stop-color="#2c2453"/></linearGradient>'
             f'<radialGradient id="mg"><stop offset="0" stop-color="#f6ecd2" stop-opacity=".45"/><stop offset="1" stop-color="#f6ecd2" stop-opacity="0"/></radialGradient>'
             f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="26"/></clipPath></defs>')
    s.append('<g clip-path="url(#fr)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    s.append(stars(rng, 80, 0, 0, W, 170, twinkle=.5))
    s.append(f'<g class="moon"><circle cx="600" cy="150" r="120" fill="url(#mg)"/><g filter="url(#glow)">{crescent(600, 150, 38, "fm")}</g></g>')
    s.append(f'<path d="{ridge(random.Random(21), 196, 26, W, H)}" fill="#1a1b42"/>')
    s.append(f'<path d="{ridge(random.Random(8), 214, 16, W, H)}" fill="#0c0d22"/>')
    s.append(fireflies(rng, 10, 100, 180, 1100, 215, "#f3d9a0"))
    s.append(text_path("Create Beyond Limits.", 600, 66, 30, "serif", MOON, anchor="middle")[0])
    s.append(text_path("MOONCREST GROUP", 603, 94, 13, "sans600", SILVER, ls=7, anchor="middle", extra=' opacity=".75"')[0])
    s.append("</g></svg>")
    return "".join(s)


SOCIALS = [
    # slug, label, kanji, accent
    ("youtube", "YouTube", "映", "#ff6b6b"),
    ("twitch", "Twitch", "配", "#a98bff"),
    ("discord", "Discord", "話", "#8fa3ff"),
    ("mlbclient", "MLBClient", "桜", "#ff5c9c"),
    ("gunslol", "guns.lol", "月", GOLD),
]


def pill(label: str, kanji: str, accent: str) -> str:
    H = 60
    tp, tw = text_path(label, 0, 0, 19, "sans600", MOON)
    W = int(tw + 112)
    css = f".k{{font:400 17px {CJK};fill:{accent}}}"
    s = [svg_open(W, H, label, css)]
    s.append(f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient></defs>')
    s.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{(H - 2) / 2}" fill="url(#g)" stroke="{accent}" stroke-opacity=".45"/>')
    s.append(f'<circle cx="31" cy="30" r="16" fill="{accent}" opacity=".14"/>')
    s.append(f'<text class="k" x="31" y="36" text-anchor="middle">{kanji}</text>')
    s.append(text_path(label, 60, 37, 19, "sans600", MOON)[0])
    s.append(sparkle(W - 26, 30, 5, accent, d=3.5))
    s.append("</svg>")
    return "".join(s)


def main() -> None:
    for slug, label, kanji, accent in SOCIALS:
        write(ASSETS / "social" / f"{slug}.svg", pill(label, kanji, accent))
    write(ASSETS / "header.svg", header())
    write(ASSETS / "typing.svg", typing())
    for slug, title, kanji in [("about", "About", "自己紹介"), ("projects", "Projects", "作品"),
                               ("stats", "Activity", "軌跡"), ("stack", "Tech Stack", "道具"),
                               ("connect", "Connect", "縁")]:
        write(ASSETS / "sections" / f"{slug}.svg", section(title, kanji))
    for i, p in enumerate(PROJECTS, 1):
        write(ASSETS / "projects" / f"{p[0]}.svg", banner(i, len(PROJECTS), *p))
    write(ASSETS / "footer.svg", footer())


if __name__ == "__main__":
    main()
