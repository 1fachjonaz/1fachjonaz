"""Shared look for every SVG in this profile: palette, fonts, starfields, frames.

Everything here is plain Python (stdlib only) so the GitHub Action can run it
without installing anything. Fonts are embedded as base64 so the SVGs render
the same everywhere, even inside GitHub's <img> sandbox.
"""
from __future__ import annotations

import base64
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# Mooncrest palette: midnight navy, silver blue, moon cream, crest gold.
NAVY = "#101522"
NAVY_DEEP = "#070912"
INK = "#0b0f1f"
SILVER = "#d9e0eb"
MOON = "#fbf6ea"
MOON_SHADE = "#d9c9a6"
GOLD = "#e6b877"
VIOLET = "#7c6cf0"
MIST = "#8d96b8"

SERIF = "'MC Serif', 'Cormorant Garamond', Georgia, 'Times New Roman', serif"
SANS = "'MC Sans', 'Hanken Grotesk', 'Segoe UI', Helvetica, Arial, sans-serif"
CJK = "'Hiragino Mincho ProN', 'Yu Mincho', 'Noto Serif CJK JP', 'Noto Serif JP', 'MS Mincho', serif"

_FONT_FILES = {
    "serif": ("MC Serif", "cormorant-garamond-latin-600-normal.woff2", 600),
    "sans": ("MC Sans", "hanken-grotesk-latin-400-normal.woff2", 400),
    "sans600": ("MC Sans", "hanken-grotesk-latin-600-normal.woff2", 600),
}


def font_css(*keys: str) -> str:
    rules = []
    for key in keys:
        family, filename, weight = _FONT_FILES[key]
        data = base64.b64encode((FONTS / filename).read_bytes()).decode()
        rules.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
        )
    return "".join(rules)


BASE_CSS = """
@keyframes tw{0%,100%{opacity:.18}50%{opacity:1}}
@keyframes drift{from{transform:translateX(0)}to{transform:translateX(-60px)}}
@keyframes rise{0%{transform:translate(0,0);opacity:0}15%{opacity:1}85%{opacity:.9}100%{transform:translate(var(--dx,12px),-70px);opacity:0}}
@keyframes breathe{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.tw{animation:tw var(--d,4s) ease-in-out infinite;animation-delay:var(--o,0s)}
.breathe{animation:breathe 6s ease-in-out infinite}
.spin{transform-box:fill-box;transform-origin:center;animation:spin var(--d,60s) linear infinite}
.floaty{animation:floaty 7s ease-in-out infinite}
.fly{animation:rise var(--d,7s) ease-in-out infinite;animation-delay:var(--o,0s)}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def svg_open(w: int, h: int, title: str, css: str = "", fonts=()) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        f"<style>{font_css(*fonts)}{BASE_CSS}{css}</style>"
    )


def stars(rng: random.Random, n: int, x0: float, y0: float, x1: float, y1: float,
          color: str = "#ffffff", rmin: float = .4, rmax: float = 1.6, twinkle: float = .45,
          avoid: tuple = ()) -> str:
    """Random starfield; `avoid` is a list of (x0, y0, x1, y1) boxes kept clear (text)."""
    out = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = y0 + (y1 - y0) * rng.random() ** 1.6  # denser near the top
        r = rng.uniform(rmin, rmax) * (1.0 if rng.random() > .08 else 1.8)
        op = rng.uniform(.35, .95)
        if any(ax0 <= x <= ax1 and ay0 <= y <= ay1 for ax0, ay0, ax1, ay1 in avoid):
            continue
        if rng.random() < twinkle:
            out.append(
                f'<circle class="tw" style="--d:{rng.uniform(2.6, 6.5):.1f}s;--o:-{rng.uniform(0, 6):.1f}s" '
                f'cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}"/>'
            )
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}"/>')
    return "".join(out)


def sparkle(x: float, y: float, s: float, color: str = MOON, cls: str = "tw", d: float = 4, o: float = 0) -> str:
    """Four-point anime sparkle."""
    p = (f"M{x},{y - s} Q{x + s * .14},{y - s * .14} {x + s},{y} Q{x + s * .14},{y + s * .14} {x},{y + s} "
         f"Q{x - s * .14},{y + s * .14} {x - s},{y} Q{x - s * .14},{y - s * .14} {x},{y - s}Z")
    return f'<path class="{cls}" style="--d:{d}s;--o:-{o}s" d="{p}" fill="{color}"/>'


def fireflies(rng: random.Random, n: int, x0, y0, x1, y1, color: str) -> str:
    out = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        out.append(
            f'<g class="fly" style="--d:{rng.uniform(6, 11):.1f}s;--o:-{rng.uniform(0, 10):.1f}s;'
            f'--dx:{rng.uniform(-25, 25):.0f}px">'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(1.6, 2.8):.1f}" fill="{color}" filter="url(#glow)"/></g>'
        )
    return "".join(out)


def glow_filter(fid: str = "glow", std: float = 3) -> str:
    return (
        f'<filter id="{fid}" x="-200%" y="-200%" width="500%" height="500%">'
        f'<feGaussianBlur stdDeviation="{std}" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def crescent(cx: float, cy: float, r: float, mid: str, cut_dx: float = .38, cut_dy: float = -.28,
             fill: str = "url(#moonGrad)", bg_cut_r: float = .86) -> str:
    """Brand crescent: a full disc with an offset disc masked out."""
    return (
        f'<mask id="{mid}"><rect x="{cx - r * 2}" y="{cy - r * 2}" width="{r * 4}" height="{r * 4}" fill="#fff"/>'
        f'<circle cx="{cx + r * cut_dx:.1f}" cy="{cy + r * cut_dy:.1f}" r="{r * bg_cut_r:.1f}" fill="#000"/></mask>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" mask="url(#{mid})"/>'
    )


def moon_grad(gid: str = "moonGrad") -> str:
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{MOON}"/><stop offset="1" stop-color="{MOON_SHADE}"/></linearGradient>')


def ridge(rng: random.Random, y: float, amp: float, w: int, h: int, step: int = 24, jag: float = .35) -> str:
    """Smooth mountain silhouette path across the full width."""
    import math
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    fr = [rng.uniform(.004, .007), rng.uniform(.011, .016), rng.uniform(.025, .04)]
    pts = []
    for x in range(-step, w + step * 2, step):
        v = (math.sin(x * fr[0] + ph[0]) * .55 + math.sin(x * fr[1] + ph[1]) * .3
             + math.sin(x * fr[2] + ph[2]) * .15)
        v += rng.uniform(-jag, jag) * .25
        pts.append((x, y - v * amp))
    d = f"M{pts[0][0]},{h} L{pts[0][0]},{pts[0][1]:.1f}"
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d += f" Q{xa},{ya:.1f} {(xa + xb) / 2:.1f},{(ya + yb) / 2:.1f}"
    d += f" L{pts[-1][0]},{h}Z"
    return d


def text_width(s: str, size: float, key: str = "serif") -> float:
    """Measure text with the embedded font (needs fontTools; build-time only)."""
    from fontTools.ttLib import TTFont  # local import: Action does not need it

    cache = text_width.__dict__.setdefault("_c", {})
    if key not in cache:
        f = TTFont(FONTS / _FONT_FILES[key][1])
        cache[key] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    cmap, hmtx, upm = cache[key]
    total = 0
    for ch in s:
        g = cmap.get(ord(ch)) or cmap.get(ord("n"))
        total += hmtx[g][0]
    return total * size / upm


def _font(key: str):
    from fontTools.ttLib import TTFont

    cache = _font.__dict__.setdefault("_c", {})
    if key not in cache:
        f = TTFont(FONTS / _FONT_FILES[key][1])
        cache[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm, _kern_pairs(f))
    return cache[key]


def _kern_pairs(f) -> dict:
    """Flatten GPOS pair-adjustment kerning (format 1 + 2) into a dict."""
    pairs: dict = {}
    if "GPOS" not in f:
        return pairs
    for lookup in f["GPOS"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            if lookup.LookupType == 9:
                st = st.ExtSubTable
            if getattr(st, "LookupType", lookup.LookupType) != 2:
                continue
            if st.Format == 1:
                for g1, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for pv in ps.PairValueRecord:
                        v = getattr(pv.Value1, "XAdvance", 0) or 0
                        if v:
                            pairs.setdefault((g1, pv.SecondGlyph), v)
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs
                c2 = st.ClassDef2.classDefs
                cov = st.Coverage.glyphs
                by2: dict = {}
                for g, c in c2.items():
                    by2.setdefault(c, []).append(g)
                for g1 in cov:
                    rec = st.Class1Record[c1.get(g1, 0)]
                    for ci, r2 in enumerate(rec.Class2Record):
                        v = getattr(r2.Value1, "XAdvance", 0) or 0
                        if v and ci in by2:
                            for g2 in by2[ci]:
                                pairs.setdefault((g1, g2), v)
    return pairs


def text_path(s: str, x: float, y: float, size: float, key: str = "serif", fill: str = MOON,
              ls: float = 0, anchor: str = "start", extra: str = "") -> tuple[str, float]:
    """Render text as outlines (no font loading in GitHub's <img> sandbox).

    Returns (svg_path_element, advance_width). Uses lining figures and kerning.
    """
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    f, gs, cmap, hmtx, upm, kern = _font(key)
    names = []
    for ch in s:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        if ch.isdigit() and f"{g}.lf" in gs:
            g = f"{g}.lf"
        names.append(g)
    sc = size / upm
    adv = []
    for i, g in enumerate(names):
        a = hmtx[g][0]
        if i + 1 < len(names):
            a += kern.get((g, names[i + 1]), 0)
        adv.append(a * sc + ls)
    width = sum(adv) - (ls if adv else 0)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = x
    for g, a in zip(names, adv):
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
        cx += a
    d = pen.getCommands()
    return f'<path d="{d}" fill="{fill}"{extra}/>', width


def write(path: Path, svg: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}  ({len(svg) / 1024:.0f} KB)")
