"""Section titles, lantern tech stack, social buttons, footer."""
from __future__ import annotations

import json
import math
import random

from cards import RUNYX_MARK
from scenery import (SCENE_CSS, brush, cat, cumulus, full_moon, grass, milky_way, mix, petals, poly_ridge,
                     radial, ridge_path, vgrad)
from theme import FONTS, GOLD, INK, MOON, stars, svg_open, text_path

ICONS = json.loads((FONTS / "icons.json").read_text())   # simple-icons (CC0), 24x24 paths

SECTIONS = [("projects", "Projects", "作品"), ("stats", "Activity", "軌跡"), ("stack", "Tech Stack", "道具"), ("connect", "Connect", "縁")]

STACK = [("rust", "Rust", "#ffb38a"), ("tauri", "Tauri", "#ffd166"), ("typescript", "TypeScript", "#7db8ff"), ("javascript", "JavaScript", "#ffe36e"),
         ("react", "React", "#7fe3ff"), ("vite", "Vite", "#c9a2ff"), ("html5", "HTML", "#ff9a76"), ("css", "CSS", "#c79bff"),
         ("python", "Python", "#8fc4ff"), ("openjdk", "Java", "#ffc08a"), ("claude", "Claude", "#ffab8a")]

SOCIALS = [("youtube", "YouTube", "youtube", "#ff6b7a"), ("twitch", "Twitch", "twitch", "#b794ff"), ("discord", "Discord", "discord", "#93a4ff"),
           ("runyx-client", "Runyx Client", "runyx", "#f0652f"), ("gunslol", "guns.lol", "月", GOLD), ("nametag", "nametag.gg", "夜", "#7fdcb4")]


def icon(name, x, y, size, fill, opacity=1) -> str:
    k = size / 24
    return f'<path transform="translate({x - size / 2:.1f} {y - size / 2:.1f}) scale({k:.3f})" d="{ICONS[name]}" fill="{fill}" opacity="{opacity}"/>'


def section(idx: int, title: str, kanji: str) -> str:
    """Title with the moon waxing one step further in every section."""
    W, H = 760, 92
    s = [svg_open(W, H, title), '<defs><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="#8d96b8" stop-opacity="0"/><stop offset="1" stop-color="#8d96b8" stop-opacity=".7"/></linearGradient></defs>']
    hp, tw = text_path(title, 0, 0, 46, "serif", MOON)
    kw = 34 * len(kanji)
    total = 40 + 20 + tw + 18 + kw
    x = (W - total) / 2
    mx, my, r = x + 18, 46, 18
    k = [.45, 0, -.5, -1][idx]                         # crescent, half, gibbous, full
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="18" fill="{INK}"/>')
    s.append(f'<circle cx="{mx}" cy="{my}" r="{r}" fill="#1b2140" stroke="#56608c" stroke-width="1"/>'
             f'<path d="M{mx},{my - r}A{r},{r} 0 0,1 {mx},{my + r}A{abs(k) * r + .01:.1f},{r} 0 0,{0 if k > 0 else 1} {mx},{my - r}Z" fill="#fdf3da"/>')
    s.append(f'<g transform="translate({x + 58:.1f} 61)">{hp}</g>' + brush(kanji, x + 58 + tw + 18, 59, 32, GOLD))
    s.append(f'<rect x="24" y="46" width="{x - 50:.0f}" height="1.2" fill="url(#l)"/><rect x="24" y="46" width="{x - 50:.0f}" height="1.2" fill="url(#l)" transform="rotate(180 {W / 2} 46.6)"/>')
    return "".join(s) + "</svg>"


def lantern(name, label, col, x, y, k, i) -> str:
    w, h = 35, 44
    ribs = "".join(f"M{-w * math.sqrt(max(0, 1 - (yy / h) ** 2)) * .97 - 1:.1f},{yy}Q0,{yy + 5} {w * math.sqrt(max(0, 1 - (yy / h) ** 2)) * .97 + 1:.1f},{yy}" for yy in (-32, -21, 21, 32))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({k})"><g class="swing" style="--o:-{i * .7:.1f}s">'
            f'<radialGradient id="g{i}"><stop offset=".3" stop-color="{col}" stop-opacity=".42"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient><circle cy="62" r="88" fill="url(#g{i})"/>'
            f'<path d="M0,0V14" stroke="#4a4468" stroke-width="2"/><rect x="-13" y="12" width="26" height="8" rx="2" fill="#17142a"/>'
            f'<g transform="translate(0 62)"><path d="M-14,{-h + 1}C{-w - 6},-34 {-w - 6},34 -14,{h - 1}H14C{w + 6},34 {w + 6},-34 14,{-h + 1}Z" fill="{col}"/>'
            f'<path d="M-8,{-h + 1}C{-w * .62},-30 {-w * .62},30 -8,{h - 1}H8C{w * .62},30 {w * .62},-30 8,{-h + 1}Z" fill="#fff8e8" opacity=".5"/>'
            f'<path d="{ribs}" stroke="{mix(col, "#2a1030", .55)}" stroke-width="1.1" fill="none" opacity=".55"/>'
            f'{icon(name, 0, 0, 33, "#1a1228")}</g>'
            f'<rect x="-13" y="104" width="26" height="8" rx="2" fill="#17142a"/><path d="M0,112v9M-4,121h8l2,17h-12Z" stroke="{mix(col, "#2a1030", .2)}" stroke-width="1.5" fill="{mix(col, "#2a1030", .2)}"/></g>'
            + text_path(label, 0, 166, 17.5, "sans600", "#ece8fa", anchor="middle")[0] + "</g>")


def stack(mobile=False) -> str:
    W, H = (640, 720) if mobile else (1200, 290)
    rng = random.Random(3)
    s = [svg_open(W, H, "Tech stack: " + ", ".join(l for _, l, _ in STACK), SCENE_CSS + "@keyframes swing{0%,100%{transform:rotate(-2.4deg)}50%{transform:rotate(2.4deg)}}.swing{animation:swing 5.4s ease-in-out infinite;animation-delay:var(--o)}"),
         "<defs>", vgrad("sk", (0, "#080a1a"), (.6, "#17153a"), (1, "#3a2658")), f'<clipPath id="c"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#sk)"/>',
         stars(rng, 90, 0, 0, W, H, twinkle=.4)]
    s.append(f'<path d="{ridge_path(poly_ridge(rng, H - 34, 20, W, H, 36), H)}" fill="#0f0d26"/>')
    rows = [STACK[:4], STACK[4:8], STACK[8:]] if mobile else [STACK]
    k = 1.12 if mobile else 1
    i = 0
    for ri, row in enumerate(rows):
        y0 = 24 + ri * 228
        sag = 26 if mobile else 40
        f = lambda x: y0 + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)
        s.append(f'<path d="M-10,{y0}Q{W / 2},{y0 + 2 * sag} {W + 10},{y0}" stroke="#4a4468" stroke-width="2.4" fill="none"/>')
        pitch = W / len(row) if not mobile else W / 4
        x = W / 2 - pitch * (len(row) - 1) / 2
        for name, label, col in row:
            s.append(lantern(name, label, col, x, f(x), k, i))
            x += pitch
            i += 1
    s.append(petals(rng, 7, 0, W, H))
    s.append(f'</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="#b9a5ff" stroke-opacity=".28" stroke-width="2"/></svg>')
    return "".join(s)


def social(label, mark, col) -> str:
    """mark: an icon name, "runyx" for the Runyx Client logo, or one brush character."""
    H = 64
    tp, tw = text_path(label, 62, 39.5, 21, "sans600", "#fffaf0")
    W = 206
    s = [svg_open(W, H, label, "@keyframes sheen{0%,70%{transform:translateX(-120px)}100%{transform:translateX(360px)}}.sheen{animation:sheen 7s ease-in-out infinite}"),
         f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{mix(col, "#0b0f1f", .72)}"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
         f'<clipPath id="c"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17"/></clipPath></defs><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#g)"/>'
         f'<path class="sheen" d="M0,0h46l-26,{H}h-46Z" fill="#fff" opacity=".08"/>']
    if mark == "runyx":
        s.append(f'<path transform="translate(23 17.5) scale(.29)" d="{RUNYX_MARK}" fill="{col}"/>')
    else:
        s.append(icon(mark, 36, 32, 26, col) if mark in ICONS else brush(mark, 19, 44, 32, col))
    s.append(tp + "</g>")
    s.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{col}" stroke-opacity=".6" stroke-width="1.6"/></svg>')
    return "".join(s)


def footer() -> str:
    W, H = 1200, 300
    rng = random.Random(31)
    mx, my = 600, 206
    s = [svg_open(W, H, "Create Beyond Limits. Mooncrest Group.", SCENE_CSS), "<defs>",
         vgrad("sky", (0, "#070a18"), (.45, "#1a1a48"), (.8, "#573a78"), (1, "#9a5a8c")), radial("glow", "#ffeec8", .7, .32, .22),
         '<radialGradient id="lampg"><stop offset="0" stop-color="#ffd48a" stop-opacity=".8"/><stop offset="1" stop-color="#ffd48a" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#sky)"/>',
         milky_way(rng, 0, 190, 900, -60, 90, 240), stars(rng, 110, 0, 0, W, 190, twinkle=.45, avoid=((340, 20, 860, 110),))]
    s.append(f'<circle cx="{mx}" cy="{my}" r="250" fill="url(#glow)"/>' + full_moon(mx, my, 88))
    s.append(f'<g class="cl" style="--d:40s">{cumulus(rng, 190, 262, 520, 130, "#2f2a66", "#5b4a92", "#c3a9d8", lx=.7, ly=-.5)}{cumulus(rng, 1010, 262, 520, 120, "#2f2a66", "#5b4a92", "#c3a9d8", lx=-.7, ly=-.5)}</g>')
    crest = lambda x: 262 + 40 * (1 - math.exp(-((x - mx) / 330) ** 2)) + 2 * math.sin(x / 31)
    s.append(f'<path d="M-10,{H + 5}' + "".join(f"L{x},{crest(x):.1f}" for x in range(-10, W + 21, 14)) + f'L{W + 20},{H + 5}Z" fill="#08071a"/>')
    s.append(cat(mx - 4, 265, 58) + grass(rng, crest, 0, W, 210, 7, 22, "#08071a", "#17132f"))
    for _ in range(10):
        fx = rng.uniform(150, 1050)
        s.append(f'<g class="fly" style="--d:{rng.uniform(6, 11):.1f}s;--o:-{rng.uniform(0, 10):.1f}s"><circle cx="{fx:.0f}" cy="{crest(fx) - 6:.0f}" r="9" fill="url(#lampg)"/><circle cx="{fx:.0f}" cy="{crest(fx) - 6:.0f}" r="1.7" fill="#fff1cf"/></g>')
    s.append(petals(rng, 9, 0, W, H))
    s.append(text_path("Create Beyond Limits.", mx, 66, 42, "serif", "#fffaf0", anchor="middle")[0])
    s.append(text_path("MOONCREST GROUP", mx + 3, 96, 14, "sans600", "#d5d9f2", ls=7, anchor="middle")[0])
    s.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="28" fill="none" stroke="#c7b8ff" stroke-opacity=".22" stroke-width="1.5"/></svg>')
    return "".join(s)
