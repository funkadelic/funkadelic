"""Regenerate README.md and the profile SVGs: python3 assets/build.py

Images in a README cannot load other files, so fonts and logos are embedded.
"""

from base64 import b64encode
from html import escape
from pathlib import Path
from textwrap import wrap

OUT = Path(__file__).parent
SRC = OUT / "src"
GITHUB = "https://github.com/funkadelic"
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,monospace"
MIME = {".webp": "image/webp", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2"}
WIDTH, ART, HEIGHT = 410, 140, 298
HA = "Home Assistant integration"

THEMES = {
    "light": {
        "surface": "#eae9e9", "art": "#f8f4f4", "line": "#d7d3d3", "pill": "#bab6b6",
        "text": "#201e1d", "body": "#444141", "accent": "#0086ea",
    },
    "dark": {
        "surface": "#343434", "art": "#2c2c2c", "line": "#5e5e5e", "pill": "#7a7a7a",
        "text": "#f2f2f2", "body": "#e8e8e8", "accent": "#0f92f7",
    },
}

INTRO = "Hi, I'm Norm. These are the open-source projects I'm working on."

# (repo, title, tags, tagline, light artwork, dark artwork)
GROUPS = [
    ("Developer tools & libraries", "", [
        ("YART", "Yet Another React Table (YART)", ["TypeScript", "React component", "npm"],
         "Search, sort and paginate large datasets in the browser with no table library.",
         "yart.webp", "yart-dark.webp"),
        ("claude-nomad", "claude-nomad", ["TypeScript", "CLI", "npm", "Claude Code plugin"],
         "Syncs a full Claude Code setup across machines through a private Git repo you own.",
         "nomad.svg", "nomad.svg"),
        ("aiorainpoint", "aiorainpoint", ["Python", "PyPI"],
         "An async Python client for the RainPoint Smart+ cloud API.",
         "rainpoint.webp", "rainpoint-dark.webp"),
        ("claude-secret-scrub", "claude-secret-scrub", ["TypeScript", "Claude Code plugin"],
         "Redacts tokens, keys and passwords from tool output before Claude reads it.",
         None, None),
    ]),
    ("Home Assistant integrations",
     "Independent projects, not affiliated with the hardware makers or utilities they support.", [
        ("ha-leafstream", "ha-leafstream", ["Python", HA],
         "Lets the popular WLED lighting controller drive Nanoleaf Permanent Outdoor Lights via a software bridge.",
         "leafstream.webp", "leafstream.webp"),
        ("ha-gutcheck", "ha-gutcheck", ["Python", HA],
         "Checks your smart home for problems using Jev, TypeSafe AI's System One model, and suggests fixes for you to approve.",
         "gutcheck.png", "gutcheck-dark.png"),
        ("ha-rainpoint", "ha-rainpoint", ["Python", HA],
         "Controls RainPoint Smart+ irrigation hardware and reports its status in Home Assistant.",
         "rainpoint.webp", "rainpoint-dark.webp"),
        ("ha-acwd", "ha-acwd", ["Python", HA],
         "Imports hourly Alameda County Water District meter data into the Home Assistant Energy Dashboard.",
         "acwd.webp", "acwd-dark.webp"),
        ("ha-delta-m-series", "ha-delta-m-series", ["Python", HA],
         "Reads live production data from Delta M-series solar inverters over Bluetooth, with no cloud account or wiring.",
         "delta.svg", "delta.svg"),
    ]),
]
FULL_BLEED = {"yart.webp": 151, "yart-dark.webp": 151, "nomad.svg": 236}  # height at card width; the panel crops the bottom


def data_uri(name):
    path = SRC / name
    return f"data:{MIME[path.suffix]};base64,{b64encode(path.read_bytes()).decode()}"


def svg(width, height, label, body):
    fonts = "".join(
        f"@font-face{{font-family:Archivo;font-weight:{w};src:url({data_uri(f'archivo-{w}.woff2')})}}"
        for w in (600, 800)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}" '
        f'font-family="Archivo,system-ui,sans-serif">\n<style>{fonts}</style>\n{body}\n</svg>\n'
    )


def artwork(t, name):
    if name is None:
        return f"""<rect width="{WIDTH}" height="{ART}" fill="#0a0d0c"/>
<g font-family="{MONO}" font-size="13" fill="#e8e8e8"><text x="22" y="48"><tspan fill="#7cc34f">$</tspan> cat .env</text>
<text x="22" y="76">GITHUB_TOKEN=<tspan fill="#7cc34f">[REDACTED:github-pat]</tspan></text>
<text x="22" y="100">STRIPE_KEY=<tspan fill="#7cc34f">[REDACTED:stripe-key]</tspan></text></g>"""
    if name in FULL_BLEED:
        return (
            f'<svg width="{WIDTH}" height="{ART}">'
            f'<image width="{WIDTH}" height="{FULL_BLEED[name]}" href="{data_uri(name)}"/></svg>'
        )
    return f"""<rect width="{WIDTH}" height="{ART}" fill="{t['art']}"/><rect width="{WIDTH}" height="{ART}" fill="url(#glow)"/>
<image x="75" y="35" width="260" height="70" href="{data_uri(name)}"/>"""


def card(t, title, tags, tagline, art):
    lines = wrap(tagline, 46)
    assert len(lines) <= 3, f"{title}: tagline needs more than three lines"
    pills, x = [], 20
    for tag in tags:
        width = round(len(tag) * 6.3 + 18)
        pills.append(
            f'<rect x="{x}.5" y="{ART + 47}.5" width="{width}" height="21" rx="10.5" fill="none" stroke="{t["pill"]}"/>'
            f'<text x="{x + width / 2}" y="{ART + 62}" text-anchor="middle">{tag}</text>'
        )
        x += width + 6
    assert x <= WIDTH - 14, f"{title}: tags too wide"
    text = "".join(f'<tspan x="20" y="{ART + 95 + i * 21}">{escape(line)}</tspan>' for i, line in enumerate(lines))
    # Transparent space below the card keeps a gap when cards stack on a phone.
    return svg(WIDTH, HEIGHT + 10, f"{title}: {tagline}", f"""\
<defs><clipPath id="c"><rect width="{WIDTH}" height="{HEIGHT}" rx="12"/></clipPath>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="336" cy="25" r="150"><stop stop-color="{t['accent']}" stop-opacity=".15"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#c)"><rect width="{WIDTH}" height="{HEIGHT}" fill="{t['surface']}"/>
{artwork(t, art)}
<path d="M0 {ART}.5H{WIDTH}" stroke="{t['line']}"/></g>
<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="11.5" fill="none" stroke="{t['line']}"/>
<text x="20" y="{ART + 33}" font-size="20" font-weight="800" letter-spacing="-.5" fill="{t['text']}">{escape(title)}</text>
<g font-family="{MONO}" font-size="10.5" fill="{t['body']}">{''.join(pills)}</g>
<text font-size="15" font-weight="600" fill="{t['text']}">{text}</text>""")


def picture(name, width, alt):
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
        f'<img src="assets/{name}-light.svg" width="{width}" alt="{escape(alt)}"></picture>'
    )


def readme():
    parts = [INTRO]
    for heading, note, projects in GROUPS:
        cards = "\n".join(
            f'<a href="{GITHUB}/{repo}">{picture(repo, WIDTH, f"{title}: {tagline}")}</a>'
            for repo, title, _, tagline, *_ in projects
        )
        parts += [f"## {heading}", *([note] if note else []), f"<p>\n{cards}\n</p>"]
    return "\n\n".join(parts) + "\n"


for theme, t in THEMES.items():
    for _, _, projects in GROUPS:
        for repo, title, tags, tagline, light, dark in projects:
            art = light if theme == "light" else dark
            (OUT / f"{repo}-{theme}.svg").write_text(card(t, title, tags, tagline, art))
(OUT.parent / "README.md").write_text(readme())
