"""Generates the profile README images in assets/.

Run from this folder:  python3 build.py
Fonts are embedded (base64 woff2) because GitHub serves SVGs as images,
which cannot load external fonts.
"""

import base64
import math
import random
from pathlib import Path

ROOT = Path(__file__).parent
FONTS = ROOT.parent / "node_modules" / "@fontsource-variable"
OUT = ROOT / "assets"

ACCENT = "#ee6b35"

THEMES = {
    "dark": {
        "bg": "#0b0b0c",
        "glow": "#ee6b35",
        "glow_opacity": 0.16,
        "text": "#f4f2ee",
        "muted": "#8d8a85",
        "dot": "#f4f2ee",
        "line": "#26252a",
        "chip_bg": "#141416",
    },
    "light": {
        "bg": "#f6f4f0",
        "glow": "#ee6b35",
        "glow_opacity": 0.12,
        "text": "#141416",
        "muted": "#6d6a65",
        "dot": "#141416",
        "line": "#dedad3",
        "chip_bg": "#ffffff",
    },
}

STACK = [
    ("Backend", ["Python", "Go", "Kotlin", "Node.js", "TypeScript", "FastAPI"]),
    ("Data", ["PostgreSQL", "Redis", "Kafka"]),
    ("Infra", ["Docker", "Kubernetes", "Terraform", "Grafana"]),
    ("AI", ["PyTorch", "Hugging Face", "Evals"]),
]


def font_face(family, file):
    data = base64.b64encode((FONTS / file).read_bytes()).decode()
    return (
        f"@font-face{{font-family:'{family}';font-weight:100 900;"
        f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
    )


SANS = font_face("Geist", "geist/files/geist-latin-wght-normal.woff2")
MONO = font_face("Geist Mono", "geist-mono/files/geist-mono-latin-wght-normal.woff2")


def sphere_points(cx, cy, r, n, seed=7):
    """Fibonacci sphere, rotated and projected. Returns (x, y, depth 0..1, lit 0..1)."""
    rng = random.Random(seed)
    tilt = math.radians(-22)
    golden = math.pi * (3 - math.sqrt(5))
    pts = []
    for i in range(n):
        y = 1 - (i / (n - 1)) * 2
        rad = math.sqrt(1 - y * y)
        th = golden * i
        x, z = math.cos(th) * rad, math.sin(th) * rad
        # tilt around the x axis
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        depth = (z + 1) / 2
        # light from the upper left, toward the viewer
        lit = max(0.0, (-x * 0.55 + -y * 0.45 + z * 0.7))
        jitter = rng.uniform(-1.2, 1.2)
        pts.append((cx + x * r + jitter, cy + y * r + jitter, depth, min(1.0, lit)))
    return pts


def banner(theme):
    t = THEMES[theme]
    w, h = 1280, 420
    cx, cy, r = 1010, 210, 150
    rng = random.Random(3)

    dots = []
    for i, (x, y, depth, lit) in enumerate(sphere_points(cx, cy, r, 900)):
        if depth < 0.42:
            continue  # back of the sphere stays hidden
        size = 0.6 + depth * 1.3
        if lit > 0.62:
            fill, op = ACCENT, 0.45 + lit * 0.5
        else:
            fill, op = t["dot"], 0.12 + depth * 0.5
        cls = f' class="tw" style="animation-delay:{rng.uniform(0, 6):.2f}s"' if rng.random() < 0.08 else ""
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.2f}" fill="{fill}" opacity="{op:.2f}"{cls}/>')

    # a few loose particles drifting off the planet, like the site's morph
    for _ in range(70):
        a = rng.uniform(0, math.tau)
        d = r + rng.uniform(18, 150)
        x, y = cx + math.cos(a) * d * 1.15, cy + math.sin(a) * d * 0.75
        if x < 720 or not (12 < y < h - 12):
            continue
        op = max(0.05, 0.4 - (d - r) / 400)
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(0.5, 1.2):.2f}" fill="{t["dot"]}" opacity="{op:.2f}"/>')

    ring = (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 1.55:.0f}" ry="{r * 0.32:.0f}" fill="none" '
        f'stroke="{ACCENT}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="2 7" '
        f'transform="rotate(-14 {cx} {cy})"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Shubham Waghmare: backend engineer turned CTO">
<style>{SANS}{MONO}
.sans{{font-family:'Geist',ui-sans-serif,system-ui,sans-serif}}
.mono{{font-family:'Geist Mono',ui-monospace,monospace}}
.tw{{animation:tw 5s ease-in-out infinite}}
.pulse{{animation:pulse 2.4s ease-in-out infinite;transform-origin:center;transform-box:fill-box}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{.tw,.pulse{{animation:none}}}}
</style>
<defs>
<radialGradient id="glow" cx="{cx / w:.3f}" cy="{cy / h:.3f}" r="0.42">
<stop offset="0" stop-color="{t['glow']}" stop-opacity="{t['glow_opacity']}"/>
<stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
<rect width="{w}" height="{h}" rx="18" fill="url(#glow)"/>
{ring}
{''.join(dots)}
<g transform="translate(72 0)">
<circle class="pulse" cx="5" cy="118" r="5" fill="{ACCENT}"/>
<text class="mono" x="20" y="123" font-size="17" letter-spacing="2.4" fill="{ACCENT}">BACKEND ENGINEER → CTO</text>
<text class="sans" x="-3" y="208" font-size="76" font-weight="620" letter-spacing="-2.6" fill="{t['text']}">Shubham Waghmare</text>
<text class="sans" x="0" y="256" font-size="25" font-weight="400" fill="{t['muted']}">I build the backend systems AI products run on,</text>
<text class="sans" x="0" y="288" font-size="25" font-weight="400" fill="{t['muted']}">and lead the team that ships them.</text>
<line x1="0" y1="334" x2="520" y2="334" stroke="{t['line']}"/>
<text class="mono" x="0" y="366" font-size="17" letter-spacing="0.6" fill="{t['muted']}">shubhamwaghmare.dev</text>
<text class="mono" x="520" y="366" font-size="17" letter-spacing="0.6" fill="{t['muted']}" text-anchor="end">CTO · Hakkenz Tech</text>
</g>
</svg>
"""


def stack(theme):
    t = THEMES[theme]
    w = 800
    fs, char_w, pad, gap, row_h = 15, 15 * 0.6, 16, 10, 58
    label_w = 120
    rows = []
    for i, (label, items) in enumerate(STACK):
        y = 34 + i * row_h
        parts = [
            f'<text class="mono" x="32" y="{y + 23}" font-size="13" letter-spacing="2" fill="{ACCENT}">{label.upper()}</text>'
        ]
        x = 32 + label_w
        for name in items:
            cw = len(name) * char_w + pad * 2
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cw:.0f}" height="36" rx="18" fill="{t["chip_bg"]}" stroke="{t["line"]}"/>'
                f'<text class="mono" x="{x + cw / 2:.1f}" y="{y + 23}" font-size="{fs}" text-anchor="middle" fill="{t["text"]}">{name}</text>'
            )
            x += cw + gap
        rows.append("".join(parts))
    h = 34 + len(STACK) * row_h + 10
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech stack: {', '.join(n for _, items in STACK for n in items)}">
<style>{MONO}.mono{{font-family:'Geist Mono',ui-monospace,monospace}}</style>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
{''.join(rows)}
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        (OUT / f"banner-{theme}.svg").write_text(banner(theme))
        (OUT / f"stack-{theme}.svg").write_text(stack(theme))
    print("wrote", sorted(p.name for p in OUT.iterdir()))
