"""Shared look for every SVG in this profile: palette, starfields, outlined text.

Lettering is drawn as outlines (fontTools), so nothing depends on fonts loading
inside GitHub's <img> sandbox.
"""
from __future__ import annotations

import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# Mooncrest palette: midnight navy, silver blue, moon cream, crest gold.
INK = "#0b0f1f"
SILVER = "#d9e0eb"
MOON = "#fbf6ea"
GOLD = "#e6b877"
MIST = "#8d96b8"


_FONT_FILES = {
    "serif": ("MC Serif", "cormorant-garamond-latin-600-normal.woff2", 600),
    "sans": ("MC Sans", "hanken-grotesk-latin-400-normal.woff2", 400),
    "sans600": ("MC Sans", "hanken-grotesk-latin-600-normal.woff2", 600),
}


BASE_CSS = """
@keyframes tw{0%,100%{opacity:.18}50%{opacity:1}}
@keyframes rise{0%{transform:translate(0,0);opacity:0}15%{opacity:1}85%{opacity:.9}100%{transform:translate(var(--dx,12px),-70px);opacity:0}}
@keyframes spin{to{transform:rotate(360deg)}}
.tw{animation:tw var(--d,4s) ease-in-out infinite;animation-delay:var(--o,0s)}
.spin{transform-box:fill-box;transform-origin:center;animation:spin var(--d,60s) linear infinite}
.fly{animation:rise var(--d,7s) ease-in-out infinite;animation-delay:var(--o,0s)}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def svg_open(w: int, h: int, title: str, css: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        f"<style>{BASE_CSS}{css}</style>"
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
