"""Builds all static artwork of the profile README.

    pip install fonttools brotli
    python scripts/build_assets.py

What to edit where:
    header.py   USER, TYPING_LINES and the moonlit scene (also the mobile crop)
    cards.py    PROJECTS: title, status, text, colours and the scene of each card
    panels.py   STACK, SOCIALS, section titles, footer
"""
from __future__ import annotations

from cards import cards
from header import header
from panels import SECTIONS, SOCIALS, footer, section, social, stack
from theme import ROOT, write

ASSETS = ROOT / "assets"


def main() -> None:
    write(ASSETS / "header.svg", header())
    write(ASSETS / "header-mobile.svg", header(mobile=True))
    for i, (slug, title, kanji) in enumerate(SECTIONS):
        write(ASSETS / "sections" / f"{slug}.svg", section(i, title, kanji))
    for name, svg in cards().items():
        write(ASSETS / "projects" / f"{name}.svg", svg)
    write(ASSETS / "stack.svg", stack())
    write(ASSETS / "stack-mobile.svg", stack(mobile=True))
    for slug, label, mark, colour in SOCIALS:
        write(ASSETS / "social" / f"{slug}.svg", social(label, mark, colour))
    write(ASSETS / "footer.svg", footer())


if __name__ == "__main__":
    main()
