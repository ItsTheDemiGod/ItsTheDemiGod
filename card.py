"""Draws the profile card (dark and light SVG) from the public GitHub API. Standard library only."""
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
W, H = 840, 430
THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", line="#30363d", text="#e6edf3", dim="#8b949e", accent="#ff7b72",
                 langs=["#ff7b72", "#79c0ff", "#d2a8ff", "#7ee787", "#ffa657", "#8b949e"]),
    "light": dict(bg="#ffffff", bar="#f6f8fa", line="#d0d7de", text="#1f2328", dim="#59636e", accent="#cf222e",
                  langs=["#cf222e", "#0969da", "#8250df", "#1a7f37", "#bc4c00", "#59636e"]),
}


def fetch_repos():
    # shortcut: reads the first 100 repos only, add paging when the account passes that
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
                                 headers={"User-Agent": "profile-card"})
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return [r for r in json.load(res) if not r["fork"] and r["name"] != USER]


def pulse_path():
    """A PPG-like pulse wave: a tall systolic peak, then the smaller dicrotic bump."""
    points = []
    for x in range(0, W + 1, 3):
        t = (x % 140) / 140
        y = 46 * math.exp(-((t - 0.25) / 0.075) ** 2) + 17 * math.exp(-((t - 0.52) / 0.09) ** 2)
        points.append(f"{x},{178 - y:.1f}")
    return "M" + " L".join(points)


def render(repos, c):
    langs = Counter(r["language"] for r in repos if r["language"]).most_common()
    top = langs[:5]
    if other := sum(n for _, n in langs[5:]):
        top.append(("Other", other))
    total = sum(n for _, n in top) or 1

    bar, legend, x, lx = "", "", 32.0, 32.0
    for (name, n), color in zip(top, c["langs"]):
        w = (W - 64) * n / total
        bar += f'<rect x="{x:.1f}" y="366" width="{max(w - 3, 1):.1f}" height="8" rx="2" fill="{color}"/>'
        label = f"{name.replace('Jupyter Notebook', 'Jupyter')} {n}"
        legend += (f'<circle cx="{lx + 4:.1f}" cy="397" r="4" fill="{color}"/>'
                   f'<text x="{lx + 14:.1f}" y="402" class="dim">{escape(label)}</text>')
        x, lx = x + w, lx + 14 + len(label) * 8.5 + 24

    rows = [
        ("studying", "B.Tech AI & ML, Karunya Institute, 2023-2027"),
        ("based in", "Coimbatore, India"),
        ("works on", "health AI, audit tools, local LLM agents"),
        ("latest", ", ".join(r["name"] for r in repos[:3])[:78]),
        ("repos", f"{len(repos)} public, by main language:"),
    ]
    info = "".join(f'<text x="32" y="{224 + i * 27}" class="key">{k}</text>'
                   f'<text x="136" y="{224 + i * 27}">{escape(v)}</text>' for i, (k, v) in enumerate(rows))
    pulse = pulse_path()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Demian Sharwin, health AI and full-stack developer">
<style>
text {{ font: 15px ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; fill: {c["text"]}; }}
.key {{ fill: {c["accent"]}; }}
.dim {{ font-size: 14px; fill: {c["dim"]}; }}
.name {{ font-size: 38px; font-weight: 700; }}
.sweep {{ stroke-dasharray: 160 840; animation: sweep 7s linear infinite; }}
@keyframes sweep {{ from {{ stroke-dashoffset: 1000; }} to {{ stroke-dashoffset: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .sweep {{ animation: none; stroke-dasharray: none; }} }}
</style>
<clipPath id="card"><rect width="{W}" height="{H}" rx="10"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{c["bg"]}"/>
<rect width="{W}" height="36" fill="{c["bar"]}"/>
<path d="M0 36H{W}" stroke="{c["line"]}"/>
<g fill="{c["line"]}"><circle cx="22" cy="18" r="6"/><circle cx="42" cy="18" r="6"/><circle cx="62" cy="18" r="6"/></g>
<text x="{W / 2}" y="23" text-anchor="middle" class="dim">demian@github: ~</text>
<text x="32" y="92" class="name">Demian Sharwin</text>
<g fill="none" stroke-width="2" stroke-linejoin="round">
<path d="{pulse}" stroke="{c["line"]}"/>
<path d="{pulse}" stroke="{c["accent"]}" pathLength="1000" class="sweep"/>
</g>
{info}
{bar}{legend}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{c["line"]}"/>
</svg>'''
    ET.fromstring(svg)  # never publish a card that does not parse
    return svg


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    repos = fetch_repos()
    assert repos, "GitHub returned no repositories"
    for theme, colors in THEMES.items():
        (out / f"card-{theme}.svg").write_text(render(repos, colors), encoding="utf-8")
