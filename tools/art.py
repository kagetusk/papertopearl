"""Original SVG illustrations for Paper to Pearl: logo, gemstones and anniversary materials."""

import math


def _shade(hexv, f):
    """Lighten (f>0) or darken (f<0) a hex colour."""
    h = hexv.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def _svg(body, uid, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            f'<defs>{defs}</defs>{body}</svg>').replace("UID", uid)


def _shadow():
    return '<ellipse cx="60" cy="106" rx="34" ry="5" fill="#1F2A44" opacity=".08"/>'


# ---------- gem cuts ----------

def round_cut(c, uid):
    pts = []
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        pts.append((60 + 22 * math.cos(a), 56 + 22 * math.sin(a)))
    table = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    facets = ""
    for i in range(8):
        a1 = math.pi / 8 + i * math.pi / 4
        a2 = a1 + math.pi / 4
        x1, y1 = 60 + 22 * math.cos(a1), 56 + 22 * math.sin(a1)
        x2, y2 = 60 + 22 * math.cos(a2), 56 + 22 * math.sin(a2)
        xo1, yo1 = 60 + 42 * math.cos(a1), 56 + 42 * math.sin(a1)
        xo2, yo2 = 60 + 42 * math.cos(a2), 56 + 42 * math.sin(a2)
        tone = _shade(c, 0.35) if i % 2 else _shade(c, -0.25)
        facets += f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {xo2:.1f},{yo2:.1f} {xo1:.1f},{yo1:.1f}" fill="{tone}" opacity=".85"/>'
    star = ""
    for i in range(8):
        a = i * math.pi / 4
        x1, y1 = 60 + 22 * math.cos(a + math.pi / 8), 56 + 22 * math.sin(a + math.pi / 8)
        star += f'<line x1="60" y1="56" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{_shade(c, 0.45)}" stroke-width=".8" opacity=".7"/>'
    defs = (f'<linearGradient id="sUID" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/>'
            f'<stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="{_shade(c, -0.6)}" stop-opacity=".35"/></linearGradient>')
    body = (_shadow() + f'<circle cx="60" cy="56" r="42" fill="{c}"/>' + facets
            + f'<polygon points="{table}" fill="{_shade(c, 0.2)}"/>' + star
            + '<circle cx="60" cy="56" r="42" fill="url(#sUID)"/>'
            + f'<circle cx="60" cy="56" r="42" fill="none" stroke="{_shade(c, -0.45)}" stroke-width="1.5"/>'
            + '<path d="M44 40 L54 36 L50 48 Z" fill="#fff" opacity=".8"/>'
            + '<path d="M70 64 L76 62 L73 69 Z" fill="#fff" opacity=".5"/>'
            + '<circle cx="78" cy="38" r="1.8" fill="#fff" opacity=".9"/>')
    return _svg(body, uid, defs)


def oval_cut(c, uid):
    inner = round_cut(c, uid)
    return inner.replace('</defs>', '</defs><g transform="translate(60 56) scale(1 0.78) translate(-60 -56)">', 1).replace("</svg>", "</g></svg>")


def emerald_cut(c, uid):
    def rect(m):
        x0, y0, x1, y1, k = 18 + m, 22 + m, 102 - m, 92 - m, 12 - m * 0.4
        return f"{x0 + k},{y0} {x1 - k},{y0} {x1},{y0 + k} {x1},{y1 - k} {x1 - k},{y1} {x0 + k},{y1} {x0},{y1 - k} {x0},{y0 + k}"
    body = _shadow()
    for i, (m, f) in enumerate([(0, -0.3), (7, 0.1), (14, -0.1), (21, 0.3)]):
        body += f'<polygon points="{rect(m)}" fill="{_shade(c, f)}"/>'
    defs = (f'<linearGradient id="sUID" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="{_shade(c, -0.6)}" stop-opacity=".35"/></linearGradient>')
    body += f'<polygon points="{rect(0)}" fill="url(#sUID)"/>'
    body += f'<g stroke="{_shade(c, 0.45)}" stroke-width=".8" opacity=".7"><path d="M18 34 L39 43 M102 34 L81 43 M18 80 L39 71 M102 80 L81 71"/></g>'
    body += f'<polygon points="{rect(0)}" fill="none" stroke="{_shade(c, -0.5)}" stroke-width="1.5"/>'
    body += '<path d="M30 30 L48 30 L36 40 Z" fill="#fff" opacity=".7"/>'
    body += '<path d="M76 70 L88 70 L80 77 Z" fill="#fff" opacity=".45"/>'
    return _svg(body, uid, defs)


def sphere(c, uid, sheen="#ffffff"):
    defs = (f'<radialGradient id="gUID" cx="38%" cy="34%" r="70%">'
            f'<stop offset="0" stop-color="{sheen}"/><stop offset=".45" stop-color="{c}"/>'
            f'<stop offset="1" stop-color="{_shade(c, -0.35)}"/></radialGradient>')
    body = (_shadow() + '<circle cx="60" cy="58" r="38" fill="url(#gUID)"/>'
            '<ellipse cx="46" cy="42" rx="9" ry="6" fill="#fff" opacity=".75"/>')
    return _svg(body, uid, defs)


def cabochon(c, uid, flecks=None, veins=False):
    defs = (f'<radialGradient id="gUID" cx="40%" cy="35%" r="75%">'
            f'<stop offset="0" stop-color="{_shade(c, 0.5)}"/><stop offset="1" stop-color="{_shade(c, -0.25)}"/></radialGradient>'
            '<clipPath id="cUID"><ellipse cx="60" cy="58" rx="44" ry="32"/></clipPath>')
    body = _shadow() + '<ellipse cx="60" cy="58" rx="44" ry="32" fill="url(#gUID)"/>'
    if flecks:
        g = '<g clip-path="url(#cUID)" opacity=".75">'
        spots = [(38, 50, 9), (62, 44, 7), (80, 60, 10), (52, 70, 8), (70, 74, 6), (30, 64, 6)]
        for (x, y, r), col in zip(spots, flecks * 2):
            g += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.6}" fill="{col}"/>'
        body += g + "</g>"
    if veins:
        body += ('<g clip-path="url(#cUID)" fill="none" stroke="#5a4a3a" stroke-width="1.3" opacity=".55">'
                 '<path d="M20 50 Q40 58 52 46 T90 52"/><path d="M34 80 Q50 66 70 72 T104 64"/></g>')
    body += '<ellipse cx="46" cy="44" rx="12" ry="6" fill="#fff" opacity=".55"/>'
    return _svg(body, uid, defs)


GEM_ART = {
    "Garnet": lambda u: round_cut("#7B1E2B", u),
    "Amethyst": lambda u: oval_cut("#7A4FA3", u),
    "Aquamarine": lambda u: emerald_cut("#7FC4CF", u),
    "Diamond": lambda u: round_cut("#D9E4EC", u),
    "Emerald": lambda u: emerald_cut("#2E8B57", u),
    "Pearl": lambda u: sphere("#EDE6DA", u),
    "Ruby": lambda u: oval_cut("#B0153A", u),
    "Peridot": lambda u: round_cut("#9DB83A", u),
    "Sapphire": lambda u: oval_cut("#1F4FA0", u),
    "Opal": lambda u: cabochon("#D8E8EC", u, flecks=["#7ad3c0", "#f29bb3", "#8fb5f2", "#f2d27a"]),
    "Topaz": lambda u: emerald_cut("#E0A43A", u),
    "Tanzanite": lambda u: oval_cut("#4B4FA8", u),
}


# ---------- anniversary materials ----------

def paper(uid):
    return _svg(_shadow() + '<path d="M30 18 H76 L92 34 V100 H30 Z" fill="#fff" stroke="#1F2A44" stroke-width="2"/>'
                '<path d="M76 18 V34 H92" fill="#EDE8F3" stroke="#1F2A44" stroke-width="2"/>'
                '<g stroke="#B8B1A5" stroke-width="2"><path d="M40 50H82M40 60H82M40 70H82M40 80H70"/></g>', uid)


def cloth(c, uid, pattern=""):
    body = (_shadow() + f'<path d="M22 38 Q60 26 98 38 L94 92 Q60 82 26 92 Z" fill="{c}" stroke="{_shade(c, -0.45)}" stroke-width="2"/>'
            f'<path d="M30 52 Q60 42 90 52 M30 66 Q60 56 90 66 M30 80 Q60 70 90 80" fill="none" stroke="{_shade(c, -0.2)}" stroke-width="1.6"/>')
    return _svg(body + pattern, uid)


def leather(uid):
    c = "#8B5A3C"
    return _svg(_shadow() + f'<rect x="22" y="28" width="76" height="62" rx="10" fill="{c}"/>'
                f'<rect x="29" y="35" width="62" height="48" rx="6" fill="none" stroke="#E9D3B8" stroke-width="2" stroke-dasharray="5 4"/>'
                '<path d="M40 50 Q60 44 80 52" stroke="#6E4630" stroke-width="2" fill="none"/>', uid)


def flower(uid):
    petals = "".join(
        f'<ellipse cx="60" cy="34" rx="12" ry="20" fill="#F2A7B8" stroke="#C25B78" stroke-width="1.5" transform="rotate({a} 60 56)"/>'
        for a in range(0, 360, 72))
    return _svg(_shadow() + '<path d="M60 70 V104" stroke="#4E8B4A" stroke-width="3"/>'
                '<path d="M60 92 Q74 82 84 88 Q72 98 60 92" fill="#6FAE5F"/>' + petals
                + '<circle cx="60" cy="56" r="10" fill="#F2C94C" stroke="#C99A1F" stroke-width="1.5"/>', uid)


def wood(uid):
    rings = "".join(f'<ellipse cx="60" cy="56" rx="{r}" ry="{r * 0.82:.1f}" fill="none" stroke="#8A5A33" stroke-width="1.4" opacity=".7"/>' for r in (8, 15, 22, 29))
    return _svg(_shadow() + '<ellipse cx="60" cy="56" rx="40" ry="33" fill="#E2B985" stroke="#7A4A26" stroke-width="5"/>' + rings, uid)


def sugar(uid):
    def cube(x, y):
        return (f'<path d="M{x} {y + 8} L{x + 16} {y} L{x + 32} {y + 8} L{x + 16} {y + 16} Z" fill="#fff" stroke="#9AA3B5" stroke-width="1.5"/>'
                f'<path d="M{x} {y + 8} V{y + 28} L{x + 16} {y + 36} V{y + 16} Z" fill="#EEF0F5" stroke="#9AA3B5" stroke-width="1.5"/>'
                f'<path d="M{x + 32} {y + 8} V{y + 28} L{x + 16} {y + 36} V{y + 16} Z" fill="#DDE1EA" stroke="#9AA3B5" stroke-width="1.5"/>')
    return _svg(_shadow() + cube(28, 62) + cube(60, 62) + cube(44, 32), uid)


def ingot(c, uid):
    defs = (f'<linearGradient id="gUID" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{_shade(c, 0.55)}"/>'
            f'<stop offset=".5" stop-color="{c}"/><stop offset="1" stop-color="{_shade(c, -0.35)}"/></linearGradient>')
    body = (_shadow() + '<path d="M30 46 L90 46 L104 88 L16 88 Z" fill="url(#gUID)" stroke="' + _shade(c, -0.5) + '" stroke-width="2"/>'
            '<path d="M30 46 L90 46 L84 56 L36 56 Z" fill="#fff" opacity=".35"/>')
    return _svg(body, uid, defs)


def vase(c, uid, pattern=False):
    body = (_shadow() + f'<path d="M48 22 H72 V30 Q90 44 88 70 Q86 98 60 100 Q34 98 32 70 Q30 44 48 30 Z" fill="{c}" stroke="{_shade(c, -0.45)}" stroke-width="2"/>'
            '<path d="M44 44 Q40 60 44 80" stroke="#fff" stroke-width="4" opacity=".45" fill="none"/>')
    if pattern:
        body += '<path d="M36 64 Q48 56 60 64 T84 64" fill="none" stroke="#2F5FA7" stroke-width="2.5"/><circle cx="60" cy="78" r="5" fill="none" stroke="#2F5FA7" stroke-width="2"/>'
    return _svg(body, uid)


LACE = '<g fill="none" stroke="#B8AFA2" stroke-width="1.2">' + "".join(
    f'<circle cx="{x}" cy="{y}" r="5"/>' for x in (38, 52, 66, 80) for y in (50, 70)) + "</g>"

MATERIAL_ART = {
    "Paper": paper,
    "Cotton": lambda u: cloth("#F4F1EA", u),
    "Leather": leather,
    "Fruit and flowers": flower,
    "Wood": wood,
    "Sugar": sugar,
    "Wool": lambda u: cloth("#D9C7A7", u),
    "Bronze": lambda u: ingot("#B07A3B", u),
    "Pottery": lambda u: vase("#C8734E", u),
    "Tin": lambda u: ingot("#AEB6BF", u),
    "Steel": lambda u: ingot("#8C99A6", u),
    "Silk": lambda u: cloth("#E8B4C4", u),
    "Lace": lambda u: cloth("#FBF8F2", u, LACE),
    "Ivory": lambda u: sphere("#EFE6D2", u),
    "Crystal": lambda u: emerald_cut("#CFE7EE", u),
    "China": lambda u: vase("#F7F7F4", u, pattern=True),
    "Silver": lambda u: ingot("#C4CBD3", u),
    "Pearl": lambda u: sphere("#EDE6DA", u),
    "Coral": lambda u: cabochon("#E8735A", u),
    "Ruby": lambda u: oval_cut("#B0153A", u),
    "Sapphire": lambda u: oval_cut("#1F4FA0", u),
    "Gold": lambda u: ingot("#D9A93A", u),
    "Emerald": lambda u: emerald_cut("#2E8B57", u),
    "Diamond": lambda u: round_cut("#D9E4EC", u),
    "Blue sapphire": lambda u: oval_cut("#2B5FC7", u),
    "Platinum": lambda u: ingot("#D7DADF", u),
}


# ---------- logo ----------

def logo_mark(size=40):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true">'
            '<defs><radialGradient id="lp" cx="35%" cy="32%" r="70%"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".5" stop-color="#E9E1F0"/><stop offset="1" stop-color="#A897BC"/></radialGradient></defs>'
            '<path d="M8 6 H28 L36 14 V40 H8 Z" fill="#fff" stroke="#1F2A44" stroke-width="2.2" stroke-linejoin="round"/>'
            '<path d="M28 6 V14 H36" fill="#F3EFE7" stroke="#1F2A44" stroke-width="2.2" stroke-linejoin="round"/>'
            '<path d="M14 20 H26 M14 26 H22" stroke="#B94A34" stroke-width="2.2" stroke-linecap="round"/>'
            '<circle cx="34" cy="34" r="10" fill="url(#lp)" stroke="#1F2A44" stroke-width="2.2"/>'
            '<ellipse cx="30.5" cy="30.5" rx="3" ry="2" fill="#fff"/></svg>')


def favicon():
    """A single pearl: lustre gradient, soft shadow side, one highlight. Reads on light and dark tabs."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
            '<defs><radialGradient id="fp" cx="36%" cy="32%" r="72%"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".45" stop-color="#F1ECF6"/><stop offset=".8" stop-color="#C9BBD9"/>'
            '<stop offset="1" stop-color="#8E7FA6"/></radialGradient>'
            '<radialGradient id="fs" cx="70%" cy="78%" r="45%"><stop offset="0" stop-color="#F6D9E4" stop-opacity=".9"/>'
            '<stop offset="1" stop-color="#F6D9E4" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="24" cy="24" r="21" fill="url(#fp)" stroke="#45204F" stroke-width="2.5"/>'
            '<circle cx="24" cy="24" r="19.5" fill="url(#fs)"/>'
            '<ellipse cx="17" cy="15.5" rx="6" ry="4" fill="#fff" transform="rotate(-30 17 15.5)"/>'
            '<circle cx="31" cy="31" r="1.6" fill="#fff" opacity=".8"/></svg>')


# ---------- occasions ----------

def calendar(month, day, accent="#B94A34"):
    """A flat desk calendar page showing a month abbreviation and day number."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="106" rx="34" ry="5" fill="#1F2A44" opacity=".08"/>'
            '<rect x="24" y="22" width="72" height="78" rx="10" fill="#fff" stroke="#1F2A44" stroke-width="2"/>'
            f'<path d="M24 32 Q24 22 34 22 H86 Q96 22 96 32 V44 H24 Z" fill="{accent}" stroke="#1F2A44" stroke-width="2"/>'
            '<g stroke="#1F2A44" stroke-width="3" stroke-linecap="round"><path d="M42 16 V28 M78 16 V28"/></g>'
            f'<text x="60" y="40" text-anchor="middle" font-family="Public Sans, Arial, sans-serif" font-weight="600" font-size="12" fill="#fff" letter-spacing="1.5">{month.upper()}</text>'
            f'<text x="60" y="84" text-anchor="middle" font-family="Georgia, serif" font-size="38" fill="#1F2A44">{day}</text>'
            '</svg>')


def bunting():
    """A string of flat bunting flags over a small calendar page, for the bank holidays page."""
    flags = ""
    colours = ["#5B2D6B", "#2F6F8F", "#C25B78", "#E0A43A", "#2E7D4F"]
    for i, c in enumerate(colours):
        x = 14 + i * 19
        y = 22 + abs(2 - i) * -2 + 4
        flags += f'<path d="M{x} {y} L{x + 17} {y} L{x + 8.5} {y + 22} Z" fill="{c}" stroke="#1F2A44" stroke-width="1.2" stroke-linejoin="round"/>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="106" rx="34" ry="5" fill="#1F2A44" opacity=".08"/>'
            '<path d="M8 24 Q60 16 112 24" fill="none" stroke="#1F2A44" stroke-width="2"/>' + flags
            + '<rect x="34" y="56" width="52" height="44" rx="7" fill="#fff" stroke="#1F2A44" stroke-width="2"/>'
            '<path d="M34 63 Q34 56 41 56 H79 Q86 56 86 63 V68 H34 Z" fill="#2F6F8F" stroke="#1F2A44" stroke-width="2"/>'
            '<g fill="#C9D9E2"><rect x="42" y="74" width="8" height="7" rx="1.5"/><rect x="56" y="74" width="8" height="7" rx="1.5"/>'
            '<rect x="70" y="74" width="8" height="7" rx="1.5"/><rect x="42" y="86" width="8" height="7" rx="1.5"/>'
            '<rect x="56" y="86" width="8" height="7" rx="1.5"/></g>'
            '<rect x="70" y="86" width="8" height="7" rx="1.5" fill="#C25B78"/></svg>')


def year_planner():
    """A wall planner with twelve small months, a few days picked out, for the calendar page."""
    marks = {(0, 0): "#5B2D6B", (1, 4): "#C25B78", (2, 5): "#5B2D6B", (4, 2): "#2F6F8F", (5, 3): "#C25B78",
             (7, 5): "#5B2D6B", (9, 1): "#2F6F8F", (11, 4): "#5B2D6B"}
    months = ""
    for i in range(12):
        x, y = 23 + (i % 4) * 19, 40 + (i // 4) * 20
        months += f'<path d="M{x} {y} H{x + 14}" stroke="#1F2A44" stroke-width="1.6"/>'
        for n in range(6):
            months += (f'<rect x="{x + (n % 3) * 5}" y="{y + 3.5 + (n // 3) * 5}" width="4" height="4" rx=".8" '
                       f'fill="{marks.get((i, n), "#DCD3E3")}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="110" rx="40" ry="4" fill="#1F2A44" opacity=".08"/>'
            '<rect x="14" y="16" width="92" height="88" rx="7" fill="#fff" stroke="#1F2A44" stroke-width="2"/>'
            '<path d="M14 23 Q14 16 21 16 H99 Q106 16 106 23 V32 H14 Z" fill="#5B2D6B" stroke="#1F2A44" stroke-width="2"/>'
            '<path d="M40 11 V21 M80 11 V21" stroke="#1F2A44" stroke-width="3" stroke-linecap="round"/>' + months + "</svg>")


# ---------- birth flowers ----------

def _stem(x=60, top=64, leaf=True):
    s = f'<path d="M{x} {top} V104" stroke="#4E8B4A" stroke-width="3" stroke-linecap="round"/>'
    if leaf:
        s += (f'<path d="M{x} 90 Q{x + 16} 78 {x + 24} 86 Q{x + 12} 98 {x} 90" fill="#6FAE5F"/>'
              f'<path d="M{x} 82 Q{x - 16} 70 {x - 24} 78 Q{x - 12} 90 {x} 82" fill="#6FAE5F"/>')
    return s


def _ring(cx, cy, n, rx, ry, dist, fill, stroke, offset=0):
    return "".join(
        f'<ellipse cx="{cx}" cy="{cy - dist}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.2" '
        f'transform="rotate({offset + i * 360 / n:.1f} {cx} {cy})"/>' for i in range(n))


def daisy_head(petal, centre, uid, n=16, rx=4.5, ry=16, layers=1):
    """Daisy, aster or chrysanthemum: a ring (or rings) of thin petals round a centre."""
    body = _shadow() + _stem(top=70)
    for k in range(layers):
        shade = _shade(petal, -0.12 * k)
        body += _ring(60, 50, n, rx - k * 0.6, ry - k * 4, ry - 2 - k * 4, shade, _shade(petal, -0.35), offset=k * 360 / n / 2)
    body += f'<circle cx="60" cy="50" r="{9 if layers == 1 else 6}" fill="{centre}" stroke="{_shade(centre, -0.35)}" stroke-width="1.2"/>'
    return _svg(body, uid)


def ruffle_head(c, uid):
    """Carnation or marigold: layered frilly rings."""
    body = _shadow() + _stem(top=72)
    for r, f in ((30, -0.2), (23, 0), (15, 0.2), (8, 0.35)):
        pts = []
        for i in range(36):
            a = i * math.pi / 18
            rr = r + (3 if i % 2 else 0)
            pts.append(f"{60 + rr * math.cos(a):.1f},{50 + rr * math.sin(a):.1f}")
        body += f'<polygon points="{" ".join(pts)}" fill="{_shade(c, f)}" stroke="{_shade(c, -0.4)}" stroke-width="1"/>'
    return _svg(body, uid)


def violet_head(uid):
    c = "#6B4FA0"
    body = _shadow() + _stem(top=72)
    for a, s in ((-35, 1), (35, 1), (-110, 0.9), (110, 0.9), (180, 1.1)):
        body += (f'<ellipse cx="60" cy="34" rx="{11 * s:.1f}" ry="{16 * s:.1f}" fill="{_shade(c, 0.1 if abs(a) < 90 else 0.25)}" '
                 f'stroke="{_shade(c, -0.4)}" stroke-width="1.2" transform="rotate({a} 60 52)"/>')
    body += '<circle cx="60" cy="52" r="5" fill="#F2C94C" stroke="#C99A1F" stroke-width="1"/>'
    return _svg(body, uid)


def daffodil_head(uid):
    body = _shadow() + _stem(top=74)
    body += _ring(60, 50, 6, 10, 18, 18, "#F7DC5C", "#C99A1F")
    body += ('<path d="M48 50 Q48 38 60 36 Q72 38 72 50 L76 62 Q60 70 44 62 Z" fill="#F2A533" stroke="#B96E12" stroke-width="1.4"/>'
             '<path d="M44 62 Q60 70 76 62" fill="none" stroke="#B96E12" stroke-width="2"/>')
    return _svg(body, uid)


def bells_head(uid):
    """Lily of the valley: an arching stem of small white bells."""
    body = (_shadow() + '<path d="M34 104 Q30 40 86 30" fill="none" stroke="#4E8B4A" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M40 104 Q70 80 72 52 Q52 70 40 104" fill="#6FAE5F"/>')
    for x, y in ((44, 52), (56, 40), (70, 34), (82, 33)):
        body += (f'<path d="M{x} {y} v4" stroke="#4E8B4A" stroke-width="1.5"/>'
                 f'<path d="M{x - 7} {y + 16} Q{x - 7} {y + 4} {x} {y + 4} Q{x + 7} {y + 4} {x + 7} {y + 16} '
                 f'Q{x + 3.5} {y + 13} {x} {y + 16} Q{x - 3.5} {y + 13} {x - 7} {y + 16} Z" fill="#fff" stroke="#9AA3B5" stroke-width="1.3"/>')
    return _svg(body, uid)


def rose_head(c, uid):
    body = _shadow() + _stem(top=74)
    body += f'<circle cx="60" cy="50" r="28" fill="{_shade(c, -0.1)}" stroke="{_shade(c, -0.45)}" stroke-width="1.6"/>'
    for r, f in ((22, 0.05), (15, 0.18), (8, 0.3)):
        body += (f'<path d="M{60 - r} 50 A{r} {r} 0 1 1 {60 + r * 0.7:.1f} {50 + r * 0.7:.1f}" fill="none" '
                 f'stroke="{_shade(c, -0.45)}" stroke-width="1.6"/>')
        body += f'<circle cx="60" cy="50" r="{r - 3}" fill="{_shade(c, f)}" opacity=".5"/>'
    return _svg(body, uid)


def spike_head(c, uid):
    """Larkspur or gladiolus: florets up a tall spike."""
    body = _shadow() + '<path d="M60 18 V104" stroke="#4E8B4A" stroke-width="3" stroke-linecap="round"/>'
    body += '<path d="M60 96 Q76 80 80 90 Q70 100 60 96" fill="#6FAE5F"/>'
    for i, (y, r) in enumerate(((26, 6), (38, 8), (51, 10), (65, 11), (79, 11))):
        x = 60 + (7 if i % 2 else -7)
        body += _ring(x, y, 5, r * 0.55, r * 0.8, r * 0.7, _shade(c, 0.2 - i * 0.06), _shade(c, -0.4), offset=i * 20)
        body += f'<circle cx="{x}" cy="{y}" r="{r * 0.3:.1f}" fill="{_shade(c, 0.6)}"/>'
    return _svg(body, uid)


def holly_head(uid):
    def leaf(rot):
        return ('<path d="M60 64 L66 54 L74 54 L76 44 L84 42 L84 32 L92 28 Q78 30 70 40 Q62 52 60 64 Z" '
                f'fill="#2E7D4F" stroke="#1D5234" stroke-width="1.4" stroke-linejoin="round" transform="rotate({rot} 60 64)"/>')
    body = _shadow() + leaf(5) + leaf(-95) + leaf(135)
    for x, y in ((53, 66), (67, 66), (60, 56)):
        body += f'<circle cx="{x}" cy="{y}" r="7" fill="#C2263A" stroke="#7E1424" stroke-width="1.3"/><circle cx="{x - 2}" cy="{y - 2}" r="1.8" fill="#fff" opacity=".7"/>'
    return _svg(body, uid)


FLOWER_ART = {
    "Carnation": lambda u: ruffle_head("#E46A92", u),
    "Violet": violet_head,
    "Daffodil": daffodil_head,
    "Daisy": lambda u: daisy_head("#FFFFFF", "#F2C94C", u),
    "Lily of the valley": bells_head,
    "Rose": lambda u: rose_head("#C2334D", u),
    "Larkspur": lambda u: spike_head("#4A68B8", u),
    "Gladiolus": lambda u: spike_head("#E2603F", u),
    "Aster": lambda u: daisy_head("#9B74C4", "#F2C94C", u, n=22, rx=3.5),
    "Marigold": lambda u: ruffle_head("#F08A1C", u),
    "Chrysanthemum": lambda u: daisy_head("#D9822B", "#B8691F", u, n=20, rx=4, ry=18, layers=3),
    "Holly": holly_head,
}


# ---------- data and widget pages ----------

def search_bars():
    """A magnifying glass over a small bar chart, for the search data page."""
    bars = "".join(f'<rect x="{22 + i * 16}" y="{94 - h}" width="11" height="{h}" rx="2" fill="{c}"/>'
                   for i, (h, c) in enumerate([(12, "#DCD3E3"), (20, "#DCD3E3"), (38, "#C25B78"), (62, "#5B2D6B"), (16, "#DCD3E3")]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="107" rx="42" ry="4" fill="#1F2A44" opacity=".08"/>' + bars
            + '<path d="M14 95 H108" stroke="#1F2A44" stroke-width="2" stroke-linecap="round"/>'
            '<path d="M88 66 L104 84" stroke="#1F2A44" stroke-width="7" stroke-linecap="round"/>'
            '<circle cx="74" cy="48" r="23" fill="#fff" fill-opacity=".35" stroke="#1F2A44" stroke-width="4"/></svg>')


def widget_window():
    """A web page with a small countdown box set into it, for the widget page."""
    lines = "".join(f'<rect x="22" y="{y}" width="{w}" height="4" rx="2" fill="#DCD3E3"/>' for y, w in ((44, 30), (52, 26), (60, 30), (68, 22), (82, 76), (90, 60)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="108" rx="42" ry="4" fill="#1F2A44" opacity=".08"/>'
            '<rect x="12" y="18" width="96" height="84" rx="7" fill="#fff" stroke="#1F2A44" stroke-width="2"/>'
            '<path d="M12 25 Q12 18 19 18 H101 Q108 18 108 25 V34 H12 Z" fill="#5B2D6B" stroke="#1F2A44" stroke-width="2"/>'
            '<g fill="#fff"><circle cx="21" cy="26" r="2.2"/><circle cx="29" cy="26" r="2.2"/><circle cx="37" cy="26" r="2.2"/></g>' + lines
            + '<rect x="60" y="42" width="40" height="34" rx="5" fill="#F6E6EB" stroke="#C25B78" stroke-width="2"/>'
            '<text x="80" y="62" text-anchor="middle" font-family="Georgia, serif" font-size="18" fill="#1F2A44">14</text>'
            '<text x="80" y="71" text-anchor="middle" font-family="Public Sans, Arial, sans-serif" font-size="7" fill="#1F2A44">days</text></svg>')


def birthday_cake():
    """A two-tier birthday cake with three candles and a small gem on the top tier, for the birthday page."""
    candles = "".join(
        f'<rect x="{x - 2.5}" y="26" width="5" height="16" rx="1.5" fill="{c}" stroke="#1F2A44" stroke-width="1.2"/>'
        f'<path d="M{x} 16 C{x + 4} 21 {x + 3} 25 {x} 25 C{x - 3} 25 {x - 4} 21 {x} 16 Z" fill="#E0A43A"/>'
        for x, c in ((46, "#C25B78"), (60, "#2F6F8F"), (74, "#C25B78")))
    dots = "".join(f'<circle cx="{x}" cy="84" r="2.4" fill="#fff"/>' for x in range(30, 92, 12))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img">'
            '<ellipse cx="60" cy="108" rx="44" ry="4" fill="#1F2A44" opacity=".08"/>'
            '<rect x="16" y="98" width="88" height="6" rx="3" fill="#DCD3E3" stroke="#1F2A44" stroke-width="1.6"/>'
            '<rect x="22" y="68" width="76" height="31" rx="5" fill="#5B2D6B" stroke="#1F2A44" stroke-width="2"/>' + dots
            + '<rect x="34" y="42" width="52" height="27" rx="5" fill="#F6E6EB" stroke="#1F2A44" stroke-width="2"/>'
            '<path d="M34 50 Q40 56 46 50 Q53 56 60 50 Q67 56 74 50 Q80 56 86 50" fill="none" stroke="#C25B78" stroke-width="2.5" stroke-linecap="round"/>'
            '<path d="M60 56 L65 61 L60 66 L55 61 Z" fill="#7A4FA3" stroke="#1F2A44" stroke-width="1.2"/>' + candles + "</svg>")
