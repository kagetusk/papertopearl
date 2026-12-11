"""Draws the Paper to Pearl logo (img/logo.svg): the name in handwritten script as outlined letters, with a pearl after it.

The letters are turned into SVG paths, so the site never loads the logo font. Run this only to change
the logo (the build just reads img/logo.svg). Needs fonttools and brotli: pip install fonttools brotli

Run:  python3 tools/wordmark.py
Fonts are in tools/logo-fonts, all under the SIL Open Font Licence.
"""
import os
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "logo-fonts")
OPTIONS = {  # font file, letter spacing as a share of the size
    "A": ("great-vibes-latin-400-normal.woff2", 0.0),  # chosen by Ace 11 Dec 2026
}
CHOSEN = "A"
INK = "#45204F"  # --brand-dark


def wordmark(font_file, track=0.0, text="Paper to Pearl", size=64, ink=INK):
    f = TTFont(os.path.join(FONTS, font_file))
    cmap, gs, upm, hmtx = f.getBestCmap(), f.getGlyphSet(), f["head"].unitsPerEm, f["hmtx"]
    xh = getattr(f["OS/2"], "sxHeight", 0) or upm * 0.45
    asc, desc = f["hhea"].ascent, -f["hhea"].descent
    s = size / upm
    base = asc * s
    x, paths = 0.0, []
    for ch in text:
        g = cmap.get(ord(ch))
        adv = hmtx[g][0] if g else upm * 0.3
        if g:
            pen = SVGPathPen(gs)
            gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, base)))
            paths.append(pen.getCommands())
        x += adv * s + track * size
    # The pearl sits on the baseline after the name, like a full stop.
    r = xh * s * 0.36
    cx, cy = x + r * 1.6, base - r
    hx, hy = cx - r * 0.33, cy - r * 0.38
    pearl = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#logo-pearl)" stroke="{ink}" stroke-width="{size * 0.02:.2f}"/>'
             f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{r * 0.3:.1f}" ry="{r * 0.2:.1f}" fill="#fff" transform="rotate(-30 {hx:.1f} {hy:.1f})"/>')
    x = cx + r * 1.3 + track * size
    w, h = x - track * size, (asc + desc) * s
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="Paper to Pearl">'
            '<defs><radialGradient id="logo-pearl" cx="36%" cy="32%" r="72%"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".45" stop-color="#F1ECF6"/><stop offset=".8" stop-color="#C9BBD9"/><stop offset="1" stop-color="#8E7FA6"/>'
            f'</radialGradient></defs><path fill="{ink}" d="{" ".join(paths)}"/>{pearl}</svg>\n')


if __name__ == "__main__":
    font_file, track = OPTIONS[sys.argv[1] if len(sys.argv) > 1 else CHOSEN]
    with open(os.path.join(ROOT, "img", "logo.svg"), "w") as out:
        out.write(wordmark(font_file, track))
    print("wrote img/logo.svg")
