"""Render the profile artwork: hero, toolbox, open-source card and contact pills.

The hero is a line-drawn doodle around Kunal meditating under a starry sky: a thin sun, dashed orbits with labelled
nodes, small yoga-pose sketches and scattered marks, all drawn here as SVG. The live activity panel
comes from the github-readme-stats deployment (/api/profile) and shares this look.

    python scripts/profile_art.py dist
"""
import base64
import math
import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, PAD = 1200, 60

T = dict(card="#0c1017", raised="#151b25", edge="#e3b26b", edge_a=.16, ink="#f5f5f7", ink2="#c9c9ce",
         mute="#9a9ca6", accent="#e3b26b", button="#e3b26b", button_ink="#1a1206")

CSS = """
text { font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', Inter, 'Segoe UI Variable Display', 'Segoe UI', Helvetica, Arial, sans-serif; }
.mono { font-family: ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace; }
.tw { animation: tw 4.5s ease-in-out infinite; }
@keyframes tw { 50% { opacity: .15; } }
.in { animation: in 1.4s cubic-bezier(.22,1,.36,1) backwards; }
@keyframes in { from { opacity: 0; transform: translateY(14px); } }
@keyframes fade { from { opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .in, .node, .fig, .open { animation-name: fade; } .pose { animation: fade 1s ease-out backwards; } .shoot { display: none; } }
"""

DEFS = (f'<linearGradient id="title" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="#fff"/><stop offset=".5" stop-color="{T["ink"]}"/>'
        f'<stop offset="1" stop-color="#a9adb8"/></linearGradient><radialGradient id="spill" gradientUnits="userSpaceOnUse" cx="960" cy="-60" r="620">'
        f'<stop offset="0" stop-color="{T["accent"]}" stop-opacity=".16"/><stop offset=".35" stop-color="#2a3a52" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="#16202c" stop-opacity="0"/></radialGradient>')


def after(seconds):
    return f'style="animation-delay:{seconds:.2f}s"'


def sky(w, h, seed):
    rng, out = random.Random(seed), []
    for i in range(16):
        x, y = rng.uniform(w * .6, w - 16), rng.uniform(14, min(h - 14, 120))
        out.append(f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" cx="{x:.0f}" cy="{y:.0f}" '
                   f'r="{rng.choice([.5, .7, .9, 1.1])}" fill="#dfe7ff" fill-opacity="{rng.uniform(.4, .85):.2f}"/>')
    x, y = rng.uniform(w * .7, w - 40), rng.uniform(26, 70)
    out.append(f'<path class="tw" d="M{x:.0f} {y - 6:.0f}Q{x:.0f} {y:.0f} {x + 6:.0f} {y:.0f}Q{x:.0f} {y:.0f} {x:.0f} {y + 6:.0f}'
               f'Q{x:.0f} {y:.0f} {x - 6:.0f} {y:.0f}Q{x:.0f} {y:.0f} {x:.0f} {y - 6:.0f}Z" fill="#e3b26b" fill-opacity=".85"/>')
    return f'<rect width="{w}" height="{h}" fill="url(#spill)"/>' + "".join(out)


def svg(w, h, label, body, t, css="", backdrop=""):
    backdrop = backdrop or sky(w, h, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}" fill="none"><style>{css}{CSS}</style><defs>{DEFS}'
            f'<clipPath id="card"><rect width="{w}" height="{h}" rx="28"/></clipPath></defs>'
            f'<rect width="{w}" height="{h}" rx="28" fill="{t["card"]}"/><g clip-path="url(#card)">{backdrop}{body}</g>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="27.25" stroke="{t["edge"]}" '
            f'stroke-opacity="{t["edge_a"]}" stroke-width="1.5"/></svg>')


# ------------------------------------------------------------------------ hero

AMBER, DOODLE = "#e3b26b", "#8e8e96"
CX, CY = 870, 250  # centre of the sun and orbits, behind Kunal's head and chest
R1, R2 = 192, 240  # orbit radii
NODES = [("PyTorch", -42), ("LLM systems", -2), ("FastAPI", 36), ("Docker", 144), ("NVIDIA NeMo", 182), ("PostgreSQL", 222)]
POSES = {  # one-line yoga doodles in a 40 x 40 box: (head, strokes)
    "lunge": ((20, 5), ["M20 9V22", "M20 10L21 -1", "M19 22L28 27L29 36", "M19 22L10 30L3 36"]),
    "warrior": ((18, 5), ["M18 9V22", "M4 13H32", "M18 22L28 28L29 36", "M18 22L4 36"]),
    "dog": ((12, 27), ["M3 36L14 22L23 9", "M23 9L35 36", "M35 36H39"]),
    "cobra": ((6, 17), ["M36 36L16 34L8 22", "M9 24L6 36"]),
}
FIGURE = dict(x=668.2, y=114.7, w=407.4, h=492)  # where the 2x figure asset sits; feet rest on y=595


def polar(r, deg, cx=CX, cy=CY):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def sun():
    rays = []
    for i in range(32):
        a, long = math.radians(i * 11.25), i % 2 == 0
        r0, r1, half = 70, 150 if long else 112, (5 if long else 3.5) * math.pi / 180
        pts = [(CX + r0 * math.cos(a - half), CY + r0 * math.sin(a - half)), (CX + r1 * math.cos(a), CY + r1 * math.sin(a)),
               (CX + r0 * math.cos(a + half), CY + r0 * math.sin(a + half))]
        rays.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    return (f'<g class="spin slow" stroke="{AMBER}" stroke-width="1.3" stroke-linejoin="round">'
            f'<path class="draw" pathLength="1" d="{"".join(rays)}" stroke-opacity=".8" fill="{AMBER}" fill-opacity=".07"/></g>'
            f'<g stroke="{AMBER}" fill="none"><circle cx="{CX}" cy="{CY}" r="64" stroke-opacity=".8" stroke-width="1.3"/>'
            f'<circle cx="{CX}" cy="{CY}" r="56" stroke-opacity=".45" stroke-dasharray="2 5"/>'
            f'<circle class="breathe" cx="{CX}" cy="{CY}" r="164" stroke-opacity=".35" stroke-dasharray="3 7"/></g>')


def orbits():
    return (f'<g class="open" fill="none" stroke="{DOODLE}" stroke-width="1.4">'
            f'<circle class="spin" cx="{CX}" cy="{CY}" r="{R1}" stroke-opacity=".55" stroke-dasharray="6 9"/>'
            f'<circle class="spin rev" cx="{CX}" cy="{CY}" r="{R2}" stroke-opacity=".38" stroke-dasharray="14 12"/>'
            f'<g class="spin fast"><circle cx="{CX + R2}" cy="{CY}" r="3.2" fill="{AMBER}" stroke="none"/></g>'
            f'<g class="spin fast rev2"><circle cx="{CX - R1}" cy="{CY}" r="2.4" fill="#d9d9de" stroke="none"/></g></g>')


def nodes():
    out = []
    for i, (label, deg) in enumerate(NODES):
        x, y = polar(R1, deg)
        ix, iy = polar(R1 - 34, deg)
        right = math.cos(math.radians(deg)) > 0
        out.append(f'<g class="node" style="animation-delay:{.9 + i * .14:.2f}s"><g class="pulse" style="animation-delay:{i * .9:.1f}s">'
                   f'<path class="flow" d="M{ix:.1f} {iy:.1f}L{x:.1f} {y:.1f}" stroke="{AMBER}" stroke-opacity=".6" stroke-dasharray="3 4"/>'
                   f'<rect x="{x - 5:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="1.5" fill="#d9d9de"/>'
                   f'<text x="{x + 16 if right else x - 16:.1f}" y="{y + 5:.1f}" text-anchor="{"start" if right else "end"}" '
                   f'class="mono" font-size="15" letter-spacing=".3" fill="#c9c9ce">{label}</text></g></g>')
    return "".join(out)


def poses():
    out = []
    spots = [("lunge", *polar(R2, -68)), ("warrior", *polar(R2, -112)), ("cobra", 598, 560), ("dog", 1112, 560)]
    for i, (name, x, y) in enumerate(spots):
        (hx, hy), strokes = POSES[name]
        out.append(f'<g transform="translate({x - 24:.1f} {y - 26:.1f}) scale(1.2)"><g class="pose" style="animation-delay:{1.2 + i * .25:.2f}s, -{i * 2.5:.1f}s">'
                   f'<circle cx="{hx}" cy="{hy}" r="3.6"/><path d="{"".join(strokes)}"/></g></g>')
    return f'<g fill="none" stroke="#d9d9de" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{"".join(out)}</g>'


def stars():
    """A quiet sky over the whole banner: pin-prick stars, a few four-point sparkles, teal motes near the sun."""
    rng, out = random.Random(7), []
    for _ in range(120):
        x, y = rng.uniform(10, W - 10), rng.uniform(8, 560)
        if 40 < x < 560 and 120 < y < 500 and rng.random() < .75:
            continue  # keep the name and description clean
        out.append(f'<circle class="tw" style="animation-duration:{rng.uniform(2.5, 7):.1f}s;animation-delay:-{rng.uniform(0, 7):.1f}s" '
                   f'cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([.5, .7, .7, .9, 1.1, 1.4])}" fill="{rng.choice(["#ffffff", "#dfe7ff", "#ffe9c4"])}" '
                   f'fill-opacity="{rng.uniform(.35, .9):.2f}"/>')
    for _ in range(14):
        r, deg = rng.uniform(80, 300), rng.uniform(0, 360)
        x, y = polar(r, deg)
        if 600 < x < 1190 and 10 < y < 560 and abs(r - R1) > 10 and abs(r - R2) > 10:
            out.append(f'<circle class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([1.6, 2.1])}" '
                       f'fill="#7fd8e6" filter="url(#soft)"/>')
    for _ in range(9):
        x, y, s = rng.uniform(560, 1180), rng.uniform(20, 540), rng.uniform(4, 7)
        out.append(f'<path class="tw" style="animation-duration:{rng.uniform(4, 8):.1f}s;animation-delay:-{rng.uniform(0, 8):.1f}s" '
                   f'd="M{x:.0f} {y - s:.1f}Q{x:.0f} {y:.0f} {x + s:.1f} {y:.0f}Q{x:.0f} {y:.0f} {x:.0f} {y + s:.1f}Q{x:.0f} {y:.0f} {x - s:.1f} {y:.0f}Q{x:.0f} {y:.0f} {x:.0f} {y - s:.1f}Z" '
                   f'fill="{rng.choice(["#ffffff", AMBER])}" fill-opacity=".85"/>')
    for _ in range(5):
        x, y = rng.uniform(80, 1100), rng.uniform(20, 300)
        out.append(f'<path class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" d="M{x - 5:.0f} {y:.0f}h10M{x:.0f} {y - 5:.0f}v10" '
                   f'stroke="{DOODLE}" stroke-width="1.2"/>')
    shooting = "".join(
        f'<g class="shoot" style="animation-delay:{d}s"><path d="M{x} {y}l-90 34" stroke="url(#trail)" stroke-width="1.6" stroke-linecap="round"/>'
        f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff"/></g>' for x, y, d in ((520, 40, 3), (1150, 70, 9.5), (300, 20, 15)))
    return "".join(out) + shooting


def floor(x, y):
    rings = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .16:.1f}" stroke-dasharray="{dash}"/>'
                    for rx, dash in ((250, "4 7"), (190, "none"), (130, "2 4")))
    spokes = "".join(f'<path d="M{x + 60 * math.cos(math.radians(a)):.1f} {y + 60 * .16 * math.sin(math.radians(a)):.1f}'
                     f'L{x + 280 * math.cos(math.radians(a)):.1f} {y + 280 * .16 * math.sin(math.radians(a)):.1f}"/>' for a in range(0, 360, 30))
    dots = "".join(f'<circle class="tw" style="animation-delay:-{i * .7:.1f}s" cx="{x + 190 * math.cos(math.radians(a)):.1f}" '
                   f'cy="{y + 190 * .16 * math.sin(math.radians(a)):.1f}" r="2.4" fill="{AMBER}" filter="url(#soft)"/>' for i, a in enumerate(range(0, 360, 45)))
    return (f'<ellipse cx="{x}" cy="{y}" rx="260" ry="46" fill="url(#pool)"/>'
            f'<g class="floor" fill="none" stroke="{AMBER}" stroke-opacity=".5" stroke-width="1.2">{rings}{spokes}</g>{dots}'
            f'<ellipse cx="{x}" cy="{y - 2}" rx="185" ry="16" fill="#000" fill-opacity=".55" filter="url(#shadow)"/>')


def hero(t):
    h, x = 620, PAD + 4
    fig = (ROOT / "assets" / "figure.webp").read_bytes()
    css = """
.spin { transform-box: view-box; transform-origin: 870px 250px; animation: spin 70s linear infinite; }
.spin.slow { animation-duration: 120s; } .spin.rev { animation-direction: reverse; animation-duration: 95s; }
.spin.fast { animation-duration: 16s; } .spin.rev2 { animation-direction: reverse; animation-duration: 23s; }
.open { transform-box: view-box; transform-origin: 870px 250px; animation: open 1.6s cubic-bezier(.22,1,.36,1) .2s backwards; }
.draw { stroke-dasharray: 1; animation: draw 2.2s cubic-bezier(.65,0,.35,1) .4s backwards; }
.breathe { animation: breathe 5s ease-in-out infinite; }
.halo { animation: glow 6s ease-in-out infinite; }
.node { animation: in .9s cubic-bezier(.22,1,.36,1) backwards; }
.pulse rect { animation: blink 5.4s ease-in-out infinite; animation-delay: inherit; }
.flow { animation: flow 1.6s linear infinite; }
.pose { animation: fade 1s ease-out backwards, float 7s ease-in-out infinite; }
.tw { animation: tw 4.5s ease-in-out infinite; }
.shoot { opacity: 0; animation: shoot 18s linear infinite; }
.floor ellipse { animation: flow 3s linear infinite; }
.fig { animation: rise 1.4s cubic-bezier(.22,1,.36,1) .1s backwards; }
.breath { transform-box: view-box; transform-origin: 870px 595px; animation: breath 6s ease-in-out infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes open { from { opacity: 0; transform: scale(.82); } }
@keyframes draw { from { stroke-dashoffset: 1; fill-opacity: 0; } }
@keyframes breathe { 50% { stroke-opacity: .1; } }
@keyframes glow { 50% { opacity: .6; } }
@keyframes blink { 0%, 78%, 100% { fill: #d9d9de; } 86% { fill: #e3b26b; } }
@keyframes flow { to { stroke-dashoffset: -14; } }
@keyframes float { 50% { transform: translateY(-4px); } }
@keyframes tw { 50% { opacity: .15; } }
@keyframes shoot { 0% { opacity: 0; transform: translate(0, 0); } 1% { opacity: 1; } 5% { opacity: 0; transform: translate(-260px, 98px); } 100% { opacity: 0; transform: translate(-260px, 98px); } }
@keyframes rise { from { opacity: 0; transform: translateY(16px); } }
@keyframes breath { 50% { transform: scale(1.008); } }
"""
    defs = (f'<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{AMBER}" stop-opacity=".28"/>'
            f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="250"><stop offset="0" stop-color="#ffd98f" stop-opacity=".55"/>'
            f'<stop offset=".22" stop-color="{AMBER}" stop-opacity=".30"/><stop offset=".55" stop-color="{AMBER}" stop-opacity=".08"/>'
            f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="760"><stop offset="0" stop-color="#16202c"/>'
            f'<stop offset=".55" stop-color="#0c1017"/><stop offset="1" stop-color="#08090c"/></radialGradient>'
            f'<linearGradient id="trail" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<filter id="soft" x="-2" y="-2" width="5" height="5"><feGaussianBlur stdDeviation="1.6"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<filter id="shadow" x="-.3" y="-2" width="1.6" height="5"><feGaussianBlur stdDeviation="10"/></filter>')
    f = FIGURE
    scene = (f'<defs>{defs}</defs><rect width="{W}" height="{h}" fill="url(#sky)"/>{stars()}'
             f'<circle class="halo" cx="{CX}" cy="{CY}" r="250" fill="url(#halo)"/>'
             f'{orbits()}{sun()}{nodes()}{poses()}{floor(CX, 592)}'
             f'<g class="fig"><g class="breath"><image x="{f["x"]}" y="{f["y"]}" width="{f["w"]}" height="{f["h"]}" '
             f'href="data:image/webp;base64,{base64.b64encode(fig).decode()}"/></g></g>')
    body = f"""<g font-weight="600" fill="url(#title)" font-size="118" letter-spacing="-5">
<text class="in" x="{x - 6}" y="236" {after(.3)}>Krishna</text><text class="in" x="{x - 6}" y="348" {after(.45)}>Kunal</text></g>
<text class="in" x="{x}" y="408" font-size="30" font-weight="600" letter-spacing="-.5" fill="{t['ink']}" {after(.7)}>Data Scientist</text>
<g class="in" font-size="23" letter-spacing="-.2" fill="{t['mute']}" {after(.85)}><text x="{x}" y="452">I build LLM systems, machine-learning</text><text x="{x}" y="484">models and the data platforms behind them.</text></g>"""
    label = ("Krishna Kunal, Data Scientist. A doodle of Kunal meditating cross-legged under a starry sky, inside a line-drawn sun "
             "and dashed orbits, with labels for PyTorch, LLM systems, FastAPI, Docker, NVIDIA NeMo and PostgreSQL.")
    return svg(W, h, label, body, t, css, scene)


# -------------------------------------------------------------------- sections

TOOLBOX = [
    ("Machine learning", ["Python", "PyTorch", "TensorFlow", "scikit-learn", "NVIDIA NeMo", "LightGBM", "OpenCV", "pandas"]),
    ("Data & backend", ["FastAPI", "PostgreSQL", "MongoDB", "MySQL", "Node.js", "ONNX", "Supabase"]),
    ("Ship", ["Docker", "Kubernetes", "AWS", "Vercel", "Next.js", "React", "TypeScript", "Git"]),
]

# Merged pull requests in other people's projects, newest first. The README links the card to the PR.
CONTRIBUTIONS = [
    dict(repo="recharts/recharts", ref="#8158", meta="27k+ stars", when="Nov 2026", status="Merged",
         summary="Fixed Bar chart labels picking the wrong data row after empty bars."),
]

ARROW = "M-6 6L6 -6M-3.5 -6.5H6.5V3.5"
PILLS = {
    "Website": "M-9.5 0a9.5 9.5 0 1 0 19 0a9.5 9.5 0 1 0 -19 0H9.5M0 -9.5C-4.8 -4.6 -4.8 4.6 0 9.5M0 -9.5C4.8 -4.6 4.8 4.6 0 9.5",
    "Email": "M-7 -7.5H7a3 3 0 0 1 3 3V4.5a3 3 0 0 1 -3 3H-7a3 3 0 0 1 -3 -3V-4.5a3 3 0 0 1 3 -3ZM-9 -5L0 1.5L9 -5",
    "LinkedIn": "M-5.5 -9.5H5.5a4 4 0 0 1 4 4V5.5a4 4 0 0 1 -4 4H-5.5a4 4 0 0 1 -4 -4V-5.5a4 4 0 0 1 4 -4ZM-4.5 -1V5M-4.5 -4.6V-4.4M-1 5V-1M-1 1.5C-1 -.5 4.5 -1.5 4.5 2V5",
    "X": "M-7.5 -8.5L7.5 8.5M7.5 -8.5L-7.5 8.5",
    "Instagram": "M-4.5 -9.5H4.5a5 5 0 0 1 5 5V4.5a5 5 0 0 1 -5 5H-4.5a5 5 0 0 1 -5 -5V-4.5a5 5 0 0 1 5 -5ZM-4.3 0a4.3 4.3 0 1 0 8.6 0a4.3 4.3 0 1 0 -8.6 0M5.2 -5.4V-5.2",
}


def icon(path, x, y, color):
    return (f'<path d="{path}" transform="translate({x:g} {y:g})" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def heading(t, title, rest):
    return (f'<text class="in" x="{PAD}" y="88" font-size="42" font-weight="600" letter-spacing="-1.4" fill="{t["ink"]}">{title}'
            f'<tspan fill="{t["mute"]}"> {rest}</tspan></text>')


def rule(t, x, y, w):
    return (f'<rect x="{x:g}" y="{y - 4}" width="8" height="8" rx="1.5" fill="#d9d9de"/>'
            f'<path d="M{x + 16:g} {y}h{w - 16:g}" stroke="{t["edge"]}" stroke-opacity=".45" stroke-width="1.3" stroke-dasharray="3 6"/>')


def toolbox(t):
    gap, top, line = 48, 146, 44
    col = (W - 2 * PAD - 2 * gap) / 3
    parts = []
    for c, (title, tools) in enumerate(TOOLBOX):
        x = PAD + c * (col + gap)
        names = "".join(f'<text x="{x + (i % 2) * (col / 2 + 14):g}" y="{top + 92 + i // 2 * line}">{escape(tool)}</text>' for i, tool in enumerate(tools))
        parts.append(f'<g class="in" {after(.15 + c * .12)}>{rule(t, x, top, col)}'
                     f'<text class="mono" x="{x:g}" y="{top + 42}" font-size="17" font-weight="500" letter-spacing=".5" fill="{t["accent"]}">{escape(title)}</text>'
                     f'<g font-size="24" font-weight="500" letter-spacing="-.3" fill="{t["ink"]}">{names}</g></g>')
    h = top + 92 + (max(len(tools) for _, tools in TOOLBOX) + 1) // 2 * line + 14
    label = "Toolbox: " + ", ".join(tool for _, tools in TOOLBOX for tool in tools)
    return svg(W, h, label, heading(t, "Toolbox.", "From notebook to production.") + "".join(parts), t)


def opensource(t):
    top, row = 134, 104
    parts = []
    for i, c in enumerate(CONTRIBUTIONS):
        y = top + i * row
        parts.append(
            f'<g class="in" {after(.15 + i * .12)}>{rule(t, PAD, y, W - 2 * PAD)}'
            f'<text x="{PAD}" y="{y + 50}" font-size="27" font-weight="600" letter-spacing="-.5" fill="{t["ink"]}">{escape(c["repo"])}'
            f'<tspan class="mono" dx="12" font-size="18" font-weight="400" letter-spacing="0" fill="{t["mute"]}">{escape(c["ref"])} · {escape(c["meta"])}</tspan></text>'
            f'<text x="{PAD}" y="{y + 84}" font-size="22" fill="{t["ink2"]}">{escape(c["summary"])}</text>'
            f'<text class="mono" x="{W - PAD - 34}" y="{y + 50}" text-anchor="end" font-size="19" font-weight="500" fill="{t["accent"]}">{escape(c["status"])}</text>'
            f'<text x="{W - PAD}" y="{y + 84}" text-anchor="end" font-size="20" fill="{t["mute"]}">{escape(c["when"])}</text>'
            f'{icon(ARROW, W - PAD - 9, y + 42, t["accent"])}</g>')
    label = "Open source: " + "; ".join(f'{c["repo"]} {c["ref"]}, {c["status"].lower()} {c["when"]}. {c["summary"]}' for c in CONTRIBUTIONS)
    return svg(W, top + len(CONTRIBUTIONS) * row + 26, label, heading(t, "Open source.", "Fixes merged upstream.") + "".join(parts), t)


def pill(t, name):
    primary = name == "Website"
    fill, ink = (t["button"], t["button_ink"]) if primary else (t["raised"], t["ink"])
    edge = "" if primary else f' stroke="{t["edge"]}" stroke-opacity=".28" stroke-width="1.2"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="56" viewBox="0 0 200 56" role="img" aria-label="{name}" fill="none">'
            f'<style>{CSS}</style><g class="in"><rect x=".6" y=".6" width="198.8" height="54.8" rx="27.4" fill="{fill}"{edge}/>{icon(PILLS[name], 36, 28, ink)}'
            f'<text x="60" y="35" font-size="20" font-weight="500" letter-spacing="-.2" fill="{ink}">{name}</text></g></svg>')


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    files = {"hero": hero(T), "toolbox": toolbox(T), "opensource": opensource(T),
             **{f"pill-{name.lower()}": pill(T, name) for name in PILLS}}
    for name, content in files.items():
        (out / f"{name}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
