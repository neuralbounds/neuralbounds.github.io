#!/usr/bin/env python3
"""Builds the site from src/ into this directory. Usage: python3 build.py"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
INK, BLUE, PALE, MUTED = "#1d1d1f", "#0071e3", "#b5d6f8", "#c7c7cc"

NAV = [("problem", "Problem"), ("background", "Background"), ("theory", "Theory"), ("research", "Research")]
PAGES = {
    "": ("Neural Bounds Lab", "An independent research initiative on the formal verification of neural networks."),
    "problem": ("The problem", "What it means to verify a neural network, and the questions that arise for spiking networks."),
    "background": ("Spiking neural networks", "What a spiking neural network is, how its neurons work, and why it is hard to verify."),
    "theory": ("Theory", "What a verification answer guarantees, how guarantees compare, and what they cost."),
    "research": ("Research", "The research directions of Neural Bounds Lab."),
}


# Figures carry their own colors and sizes, so they stay legible without the stylesheet.
def svg(width, height, body, cls="", extra=""):
    return (f'<svg class="{cls}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'aria-hidden="true"{extra}>{body}</svg>')


def rect(x, y, w, h, fill, r=2, more=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}"{more}/>'


def bounds():
    outer = inner = ""
    for x, y, h, y2, h2 in json.loads((SRC / "bounds.json").read_text()):
        outer += rect(x, y, 17, h, PALE, 8.5)
        shift = y + h / 2 - y2 - h2 / 2
        inner += rect(x, y2, 17, h2, BLUE, 8.5, f' style="--s:{h / h2:.2f};--y:{shift:.1f}px"')
    return svg(1200, 300, f'{outer}<g class="tight">{inner}</g>', "bounds", ' preserveAspectRatio="xMidYMid slice"')


def raster(rows, ink=INK, dot=MUTED):
    """'#' kept, '+' added or winning, 'o' removed, '.' silent."""
    body = ""
    for i, row in enumerate(rows.split()):
        for t, c in enumerate(row):
            x, y = t * 20, i * 30
            if c == ".":
                body += rect(x + 5, y + 11, 4, 4, dot)
            elif c == "o":
                body += rect(x + 1, y + 1, 12, 24, "none", 4, f' stroke="{BLUE}" stroke-width="2"')
            else:
                body += rect(x, y, 14, 26, ink if c == "#" else BLUE, 5)
    n = len(rows.split())
    return svg(len(rows.split()[0]) * 20 - 6, n * 30 - 4, body, "raster")


def levels():
    body = ""
    for t, v in enumerate([6, 14, 18, 9, -4, -14, -9, 2, 12, 17, 5, -6]):
        body += rect(t * 20, 43 - v - 13, 14, 26, PALE, 5) + rect(t * 20, 41.5 - v, 14, 3, INK, 1.5)
    return svg(234, 86, body, "raster")


def potentials():
    line = '<path d="{}" fill="none" stroke="{}" stroke-width="{}" stroke-linecap="round"/>'
    return svg(234, 86, line.format("M4 66C60 60 90 40 130 52S190 44 230 40", MUTED, 4)
               + line.format("M4 78C70 80 110 66 150 72S200 70 230 74", MUTED, 4)
               + line.format("M4 74C44 66 56 32 96 34S160 14 230 8", BLUE, 6), "raster")


def verdict(sat):
    x = 196 if sat else 240
    stripes = "".join(f'<path d="M{k} 180L{k + 180} 0" stroke="{INK}" stroke-width="2"/>' for k in range(0, 330, 11))
    name = "sat" if sat else "unsat"
    return svg(320, 180, f'<defs><clipPath id="{name}"><path d="M{x} 0H320V180H{x - 32}Z"/></clipPath></defs>'
               f'<path d="M36 96C28 48 78 24 122 32S208 44 204 92S158 154 108 148S42 134 36 96Z" fill="{PALE}"/>'
               f'<g clip-path="url(#{name})">{stripes}</g>'
               + (f'<circle cx="193" cy="86" r="9" fill="{BLUE}" stroke="#fff" stroke-width="3"/>' if sat else ""), "verdict")


def rings():
    c = "".join(f'<circle cx="160" cy="160" r="{r}" fill="{f}"/>' for r, f in ((104, PALE), (70, "#7ab8f5"), (36, BLUE)))
    return svg(320, 320, f'<circle cx="160" cy="160" r="142" fill="none" stroke="{INK}" stroke-width="2" '
               f'stroke-dasharray="3 7" stroke-linecap="round"/>{c}<circle cx="160" cy="160" r="6" fill="#fff"/>'
               f'<circle cx="260" cy="59" r="9" fill="{INK}"/>', "rings")


def horizon():
    body = ""
    for t in range(14):
        n = 1 + t // 2
        for k in range(n):
            body += rect(t * 24, 180 - (k + 1) * 24, 18, 18, BLUE if k == n - 1 else PALE, 5)
    return svg(330, 180, body, "horizon")


FIGURES = {
    "bounds": bounds(),
    "sat": verdict(True), "unsat": verdict(False),
    "spikes-dark": raster("+..#.#..+..# ..#...+..#.. .+..#...#..+ #...+..#...# ..+...#..+..", "#f5f5f7", "#48484a"),
    "flips": raster("#..#.+..#..# ..#...#..o.. .#..#...#..#"),
    "insert": raster("#..#.+..#..# ..#...#..#.. .#+.#...#.+#"),
    "shift": raster("#..o+...#..# ..#...#..#.. .#..#.+o...#"),
    "levels": levels(),
    "count": raster(".+..+..+..+. ...#.....#.. ......#....."),
    "first": raster(".....#..#... ..+......... .......#...#"),
    "potentials": potentials(),
    "rings": rings(), "horizon": horizon(),
}


def asset(name):
    """Content hash in the URL, so a browser never pairs a new page with an old file."""
    digest = hashlib.sha256((ROOT / "assets" / name).read_bytes()).hexdigest()[:10]
    return f"/assets/{name}?v={digest}"


def page(slug):
    title, description = PAGES[slug]
    links = "".join(f'<li><a href="/{s}/"{" aria-current=page" if s == slug else ""}>{label}</a></li>' for s, label in NAV)
    body = (SRC / f"{slug or 'home'}.html").read_text().strip()
    body = re.sub(r"\{\{asset:(.+?)\}\}", lambda m: asset(m[1]), body)
    body = re.sub(r"\{\{(.+?)\}\}", lambda m: FIGURES[m[1]], body)
    mark = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor"><rect x="1" y="4" width="3" height="9" rx="1.5"/>'
            '<rect x="6.5" y="1" width="3" height="10" rx="1.5"/><rect x="12" y="5" width="3" height="10" rx="1.5"/></svg>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title if not slug else title + " - Neural Bounds Lab"}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="https://neuralbounds.org/{slug + '/' if slug else ''}">
<link rel="icon" href="{asset('favicon.svg')}" type="image/svg+xml">
<link rel="stylesheet" href="{asset('style.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav class="bar" aria-label="Main">
<ul>
<li><a class="home" href="/"{" aria-current=page" if not slug else ""}>{mark}<span>Neural Bounds Lab</span></a></li>
{links}
</ul>
</nav>
<main id="main">
{body}
</main>
<footer>
<div>
<p>Neural Bounds Lab is an independent research initiative.</p>
<p><a href="mailto:toby@neuralbounds.org">toby@neuralbounds.org</a></p>
</div>
</footer>
</body>
</html>
"""


for slug in PAGES:
    out = ROOT / slug / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page(slug))
    print(out.relative_to(ROOT))
