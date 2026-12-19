"""Regenerate the site's SVG art: `python3 site-src/gen_art.py` from the repository root."""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets"
FONT = "font-family='ui-sans-serif,system-ui,sans-serif' text-anchor='middle'"


def svg(width: int, height: int, body: str, label: str) -> str:
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' "
        f"width='{width}' height='{height}' role='img' aria-label='{label}'>{body}</svg>\n"
    )


def box(x: int, y: int, w: int, title: str, sub: str, color: str = "#00e5ff") -> str:
    mid = x + w // 2
    return (
        f"<rect x='{x}' y='{y}' width='{w}' height='62' rx='10' fill='#0b1428' stroke='{color}'/>"
        f"<text x='{mid}' y='{y + 26}' fill='#f0f6fc' font-size='15' {FONT}>{title}</text>"
        f"<text x='{mid}' y='{y + 46}' fill='#94a3b8' font-size='11' {FONT}>{sub}</text>"
    )


def arrow(x1: int, y1: int, x2: int, y2: int) -> str:
    return (
        f"<path d='M{x1} {y1}L{x2} {y2}' stroke='#38bdf8' stroke-width='1.5' "
        "marker-end='url(#a)'/>"
    )


HEAD = (
    "<defs><marker id='a' viewBox='0 0 8 8' refX='7' refY='4' markerWidth='7' markerHeight='7' "
    "orient='auto'><path d='M0 0L8 4L0 8z' fill='#38bdf8'/></marker></defs>"
    "<rect width='100%' height='100%' fill='#050811'/>"
)

arch = HEAD
for x, title, sub in [
    (40, "CLI", "audio-build"),
    (340, "MCP server", "audio-build-mcp"),
    (640, "Python library", "audio_build"),
]:
    arch += box(x, 20, 220, title, sub)
    arch += arrow(x + 110, 82, 450, 130)
arch += box(270, 132, 360, "Core", "route · budget · post-process · provenance", "#00ff9d")
names = ["lyria", "gemini-tts", "procedural", "omni-sfx", "lyria-vertex", "fake"]
subs = ["music and song", "speech", "offline sfx", "realistic foley", "music, unverified", "tests"]
for i, (name, sub) in enumerate(zip(names, subs, strict=True)):
    arch += arrow(450, 194, 80 + i * 148, 248)
    arch += box(12 + i * 148, 250, 136, name, sub)
(OUT / "diagrams" / "architecture.svg").write_text(svg(900, 332, arch, "Architecture overview"))

flow = HEAD
steps = [
    ("1 Route", "pick a provider"),
    ("2 Reserve", "estimate vs. budget"),
    ("3 Call", "ledger records paid calls"),
    ("4 Finish", "trim, loudness, encode"),
    ("5 Save", "audio + .audio.json"),
    ("6 Archive", "history.jsonl"),
]
for i, (title, sub) in enumerate(steps):
    x, y = 20 + (i % 3) * 300, 20 + (i // 3) * 110
    flow += box(x, y, 250, title, sub, "#00ff9d" if i in (2, 5) else "#00e5ff")
    if i % 3:
        flow += arrow(x - 50, y + 31, x - 2, y + 31)
flow += arrow(745, 82, 145, 128)
(OUT / "diagrams" / "generate-flow.svg").write_text(svg(890, 212, flow, "Generate pipeline"))


def wave(x0: int, mid: int, step: int, width: int) -> str:
    heights = [10, 24, 44, 70, 36, 86, 52, 28, 60, 18, 8]
    return "".join(
        f"<rect x='{x0 + i * step}' y='{mid - h // 2}' width='{width}' height='{h}' rx='4' "
        "fill='#00e5ff'/>"
        for i, h in enumerate(heights)
    )


icon = "<rect width='128' height='128' rx='24' fill='#050811'/>" + wave(13, 64, 10, 6)
(OUT / "icon.svg").write_text(svg(128, 128, icon, "audio-build icon"))
logo = (
    "<rect width='1200' height='400' fill='#050811'/>"
    + wave(90, 200, 34, 20).replace("#00e5ff", "#38bdf8")
    + f"<text x='820' y='215' fill='#f0f6fc' font-size='88' font-weight='700' {FONT}>audio-build"
    + "</text>"
    + f"<text x='820' y='268' fill='#94a3b8' font-size='28' {FONT}>"
    + "AI audio for coding agents and humans</text>"
)
(OUT / "logo.svg").write_text(svg(1200, 400, logo, "audio-build"))
