"""Draws the profile art (hero and project tiles) as animated SVG. Standard library only."""
import json
import math
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

USER = "ItsTheDemiGod"
HIDDEN = {"PallorShift"}  # never named in the ticker
INK, CREAM, PINK, ORANGE, YELLOW, TEAL, PURPLE, RED = (
    "#1b1033", "#fff4dc", "#ff5d8f", "#ff9f1c", "#ffd93d", "#19c9b5", "#8b5cf6", "#ef3340")

# 7-row pixel letters, one string per row
FONT = {k: v.split("/") for k, v in {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#", "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####", "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####", "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#..##/#...#/#...#/.####", "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": "###/.#./.#./.#./.#./.#./###", "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#", "N": "#...#/##..#/##..#/#.#.#/#..##/#..##/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.", "P": "####./#...#/#...#/####./#..../#..../#....",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#", "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..", "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#", "-": "..../..../..../####/..../..../....", " ": ".../.../.../.../.../.../...",
}.items()}

STYLE = f'''<style>
text {{ font: 700 15px ui-sans-serif, "Segoe UI", system-ui, Helvetica, Arial, sans-serif; fill: {INK}; }}
g[class], rect[class] {{ transform-box: fill-box; transform-origin: center; }}
.bob {{ animation: bob 1.6s ease-in-out infinite alternate; }}
.rock {{ animation: rock 1.2s ease-in-out infinite alternate; }}
.spin {{ transform-box: view-box; transform-origin: 640px 190px; animation: spin 80s linear infinite; }}
.eq {{ transform-origin: bottom; animation: eq .8s ease-in-out infinite alternate; }}
.blink {{ animation: blink 4s infinite; }}
.slide {{ animation: slide 2.4s ease-in-out infinite alternate; }}
@keyframes bob {{ to {{ transform: translateY(-7px); }} }}
@keyframes rock {{ from {{ transform: rotate(-7deg); }} to {{ transform: rotate(7deg); }} }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
@keyframes eq {{ to {{ transform: scaleY(.88); }} }}
@keyframes blink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(.08); }} }}
@keyframes slide {{ from {{ transform: translateX(-55px); }} to {{ transform: translateX(55px); }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>'''


def pixel_width(word):
    return sum(len(FONT[ch][0]) + 1 for ch in word) - 1


def pixel_text(word, x, y, size, fill, depth):
    """Chunky pixel lettering with a solid drop shadow; each letter bobs on its own beat."""
    out = ""
    for i, ch in enumerate(word):
        d = "".join(f"M{x + c * size:.1f} {y + r * size:.1f}h{size:.1f}v{size:.1f}h-{size:.1f}z"
                    for r, row in enumerate(FONT[ch]) for c, bit in enumerate(row) if bit == "#")
        if d:
            shadow = "".join(f'<path d="{d}" transform="translate({s} {s})"/>' for s in range(2, depth + 1, 2))
            out += (f'<g class="bob" style="animation-delay:-{i * .23:.2f}s">'
                    f'<g fill="{INK}" stroke="{INK}" stroke-width="{size * .7:.1f}">{shadow}<path d="{d}"/></g>'
                    f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width=".6"/></g>')
        x += (len(FONT[ch][0]) + 1) * size
    return out


def svg(w, h, label, body, extra=""):
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
           f'aria-label="{escape(label)}">{STYLE}{extra}<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>'
           f'<g clip-path="url(#c)">{body}</g>'
           f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="16" fill="none" stroke="{INK}" stroke-width="6"/></svg>')
    ET.fromstring(doc)  # never publish art that does not parse
    return doc


MASCOT = f'''<g class="bob" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
<path d="M600 275v42h-20M680 275v42h20" fill="none"/>
<path d="M535 205q-34 6-40-34M745 205q34-6 44-52" fill="none"/>
<circle cx="495" cy="164" r="10" fill="{CREAM}"/><circle cx="789" cy="146" r="10" fill="{CREAM}"/>
<ellipse cx="640" cy="195" rx="112" ry="90" fill="{RED}"/>
<ellipse cx="640" cy="206" rx="76" ry="54" fill="#c81e3a" stroke="none"/>
<path d="M534 175C534 60 746 60 746 175" fill="none" stroke-width="13"/>
<rect x="514" y="160" width="32" height="58" rx="13" fill="{TEAL}"/><rect x="734" y="160" width="32" height="58" rx="13" fill="{TEAL}"/>
<path d="M568 168h144l-8 34q-4 14-20 14h-14q-14 0-18-14l-6-20h-12l-6 20q-4 14-18 14h-14q-16 0-20-14z" fill="{INK}"/>
<path d="M588 181l-6 20M601 181l-6 20M664 181l-6 20M677 181l-6 20" stroke="{CREAM}" stroke-width="4"/>
<path d="M606 238q34 30 68 0" fill="{CREAM}"/>
</g>'''


def hero(repos):
    rays = "".join(f'<path d="M640 190L{640 + 900 * a} {190 + 900 * b}L{640 + 900 * c} {190 + 900 * d}z"/>'
                   for a, b, c, d in RAYS)
    stickers, x = "", 38
    for word, color, tilt in (("HEALTH AI", TEAL, -3), ("LLM AGENTS", PINK, 2), ("FULL STACK", CREAM, -2)):
        w = len(word) * 10.5 + 26
        stickers += (f'<g transform="rotate({tilt} {x + w / 2} 262)"><rect x="{x + 4}" y="248" width="{w}" height="36" rx="9" fill="{INK}"/>'
                     f'<rect x="{x}" y="244" width="{w}" height="36" rx="9" fill="{color}" stroke="{INK}" stroke-width="3"/>'
                     f'<text x="{x + w / 2}" y="268" text-anchor="middle" textLength="{w - 26}">{word}</text></g>')
        x += w + 12

    langs = Counter(r["language"] for r in repos if r["language"]).most_common()
    top = langs[:5] + ([("Other", sum(n for _, n in langs[5:]))] if langs[5:] else [])
    peak, columns = max((n for _, n in top), default=1), ""
    for i, ((name, n), color) in enumerate(zip(top, (PINK, ORANGE, YELLOW, TEAL, PURPLE, CREAM))):
        cx = 38 + i * 128
        blocks = "".join(f'<rect x="{cx}" y="{470 - b * 9}" width="104" height="7" rx="2"/>'
                         for b in range(max(1, round(n * 11 / peak))))
        label = f"{name.replace('Jupyter Notebook', 'Jupyter')} {n}"
        columns += (f'<g class="eq" fill="{color}" style="animation-delay:-{i * .31:.2f}s">{blocks}</g>'
                    f'<text x="{cx + 52}" y="497" text-anchor="middle" style="fill:{CREAM}">{escape(label)}</text>')

    news = "  ★  ".join(["NOW PLAYING", *[r["name"] for r in repos if r["language"] and r["name"] not in HIDDEN][:3], f"{len(repos)} PUBLIC REPOS"]) + "  ★  "
    loop = len(news) * 11
    ticker = "".join(f'<text x="{k * loop}" y="541" textLength="{loop}" xml:space="preserve" style="font-size:17px">{escape(news)}</text>'
                     for k in range(3))
    move = (f'<style>.tick {{ animation: tick {loop / 45:.0f}s linear infinite; }} '
            f'@keyframes tick {{ to {{ transform: translateX(-{loop}px); }} }}</style>')
    body = f'''<rect width="840" height="560" fill="{YELLOW}"/><g class="spin" fill="{ORANGE}">{rays}</g>
{MASCOT}{pixel_text("DEMIAN", 38, 40, 10, PINK, 10)}{pixel_text("SHARWIN", 38, 138, 10, CREAM, 10)}{stickers}
<rect y="334" width="840" height="180" fill="{INK}"/>
<text x="38" y="361" style="fill:{CREAM}">B.Tech AI &amp; ML, Karunya Institute, 2023-2027. Coimbatore, India.</text>
{columns}
<rect y="514" width="840" height="46" fill="{TEAL}"/><path d="M0 514H840" stroke="{INK}" stroke-width="6"/><g class="tick">{ticker}</g>'''
    return svg(840, 560, "Demian Sharwin: health AI, LLM agents, full stack", body, move)


# Twelve sunburst wedges as (x1, y1, x2, y2) unit vectors
RAYS = [tuple(round(f(math.radians(i * 30 + o)), 4) for o in (0, 15) for f in (math.cos, math.sin)) for i in range(12)]

S = f'stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
# name: (file, title, background, title colour, artwork centred on x=200, y=58)
TILES = [
    ("hemosight", "HEMOSIGHT", PINK, YELLOW, f'''<g class="blink" {S}><path d="M130 58Q200-8 270 58Q200 124 130 58z" fill="{CREAM}"/>
<circle cx="200" cy="58" r="27" fill="{TEAL}"/><circle cx="200" cy="58" r="11" fill="{INK}"/><circle cx="210" cy="48" r="5" fill="{CREAM}" stroke="none"/></g>'''),
    ("carebridge", "CAREBRIDGE", TEAL, CREAM, f'''<g class="rock" {S}><rect x="135" y="34" width="130" height="50" rx="25" fill="{CREAM}"/>
<path d="M200 34h40a25 25 0 0 1 0 50h-40z" fill="{RED}"/><path d="M160 50h22" stroke="{PINK}"/></g>'''),
    ("gclahe", "G-CLAHE", ORANGE, CREAM, f'''<rect x="130" y="12" width="140" height="94" rx="10" fill="{INK}"/>
<g fill="none" stroke="{CREAM}" stroke-width="6" stroke-linecap="round"><path d="M200 22v74"/>
<path d="M190 34q-38-4-42 18M190 50q-32-2-36 18M190 66q-26 0-30 18M210 34q38-4 42 18M210 50q32-2 36 18M210 66q26 0 30 18"/></g>
<g class="slide"><rect x="182" y="12" width="36" height="94" fill="{TEAL}" fill-opacity=".45"/><path d="M182 12v94M218 12v94" stroke="{TEAL}" stroke-width="4"/></g>'''),
    ("evidenceweave", "EVIDENCEWEAVE", PURPLE, YELLOW, f'''<rect x="95" y="16" width="210" height="84" rx="8" fill="{INK}"/>
<path d="M112 36h90M112 54h150M112 72h70M112 88h120" stroke="{TEAL}" stroke-width="6" stroke-linecap="round"/><path d="M216 36h50" stroke="{PINK}" stroke-width="6" stroke-linecap="round"/>
<g class="slide" {S}><path d="M222 76l22 22" stroke="{ORANGE}" stroke-width="13"/><circle cx="200" cy="54" r="28" fill="{YELLOW}" fill-opacity=".45" stroke="{CREAM}" stroke-width="7"/></g>'''),
    ("benchmark", "CLINICAL BENCH", YELLOW, PINK, f'<path d="M105 100h190" {S}/>' + "".join(
        f'<rect class="eq" style="animation-delay:-{i * .3:.1f}s" x="{118 + i * 35}" y="{100 - h}" width="25" height="{h}" fill="{c}" {S}/>'
        for i, (h, c) in enumerate(((42, TEAL), (76, PINK), (58, PURPLE), (84, ORANGE), (34, RED))))),
    ("cansat", "CANSAT GCS", "#3b82f6", YELLOW, f'''<g class="rock" {S}><path d="M145 48Q200-26 255 48Q236 36 218 48Q200 36 182 48Q164 36 145 48z" fill="{PINK}"/>
<path d="M147 48l38 26M253 48l-38 26" fill="none" stroke-width="3"/><rect x="180" y="70" width="40" height="38" rx="6" fill="{CREAM}"/><path d="M180 88h40" stroke="{TEAL}"/></g>'''),
]


def tile(title, bg, color, art):
    size = min(5, 350 / pixel_width(title))
    dots = f'<pattern id="d" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="2.5" fill="{INK}" fill-opacity=".16"/></pattern>'
    return svg(400, 180, title.title(), f'<rect width="400" height="180" fill="{bg}"/><rect width="400" height="180" fill="url(#d)"/>{art}'
               + pixel_text(title, (400 - pixel_width(title) * size) / 2 - 2, 128, size, color, 4), dots)


def fetch_repos():
    # shortcut: reads the first 100 repos only, add paging when the account passes that
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
                                 headers={"User-Agent": "profile-card"})
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return [r for r in json.load(res) if not r["fork"] and r["name"] != USER]


def draw(repos, out):
    assert repos, "GitHub returned no repositories"
    out.mkdir(parents=True, exist_ok=True)
    (out / "hero.svg").write_text(hero(repos), encoding="utf-8")
    for name, *spec in TILES:
        (out / f"tile-{name}.svg").write_text(tile(*spec), encoding="utf-8")


if __name__ == "__main__":
    draw(fetch_repos(), Path(sys.argv[1] if len(sys.argv) > 1 else "dist"))
