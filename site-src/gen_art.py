"""Regenerate the logo, icons and diagrams: `python3 site-src/gen_art.py`."""

import math
from pathlib import Path

from gen_index import COMMANDS, PROVIDERS, TOOLS, VERSION

ROOT = Path(__file__).resolve().parent.parent
BG, CYAN, BLUE, GREEN, TEXT, MUTED = (
    "#050811", "#00e5ff", "#38bdf8", "#00ff9d", "#f0f6fc", "#94a3b8",
)
FONT = "font-family='ui-sans-serif,system-ui,sans-serif' text-anchor='middle'"

# 5x7 pixel glyphs, one string of bits per row, so text never depends on installed fonts.
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "6": "01110 10000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "9": "01110 10001 10001 01111 00001 00001 01110",
    ".": "00000 00000 00000 00000 00000 00000 00100",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def svg(width: int, height: int, body: str, label: str) -> str:
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' "
        f"width='{width}' height='{height}' role='img' aria-label='{label}'>{body}</svg>\n"
    )


def pixels(text: str, x: float, y: float, size: float, color: str) -> str:
    """`text` in the 5x7 font; a KeyError means a glyph is missing."""
    cells = [
        f"M{x + (i * 6 + col) * size:g} {y + row * size:g}h{size:g}v{size:g}h-{size:g}z"
        for i, char in enumerate(text)
        for row, bits in enumerate(GLYPHS[char].split())
        for col, bit in enumerate(bits)
        if bit == "1"
    ]
    return f"<path fill='{color}' d='{''.join(cells)}'/>"


def hexagon(cx: float, cy: float, r: float, color: str, width: float, fill: str = "none") -> str:
    points = " ".join(
        f"{cx + r * math.sin(math.pi * i / 3):.1f},{cy - r * math.cos(math.pi * i / 3):.1f}"
        for i in range(6)
    )
    return (
        f"<polygon points='{points}' fill='{fill}' stroke='{color}' "
        f"stroke-width='{width:g}' stroke-linejoin='round'/>"
    )


def emblem(cx: float, cy: float, r: float) -> str:
    """Hexagon shield around a waveform; all sizes scale from the radius."""
    body = hexagon(cx, cy, r, CYAN, r * 0.14).replace("<polygon", "<polygon opacity='.2'")
    body += hexagon(cx, cy, r, CYAN, r * 0.065, "#0b1428")
    body += hexagon(cx, cy, r * 0.82, BLUE, r * 0.02)
    for i, height in enumerate([0.26, 0.6, 0.98, 0.6, 0.26]):
        color = GREEN if i == 2 else CYAN
        x, h = cx + (i - 2) * r * 0.25 - r * 0.07, height * r
        body += (
            f"<rect x='{x:.1f}' y='{cy - h / 2:.1f}' width='{r * 0.14:.1f}' height='{h:.1f}' "
            f"rx='{r * 0.07:.1f}' fill='{color}'/>"
        )
    return body


def banner() -> str:
    body = f"<rect width='1200' height='360' fill='{BG}'/>"
    body += "".join(
        f"<path d='M{x} 0V360' stroke='{CYAN}' opacity='.08'/>" for x in range(0, 1201, 48)
    ) + "".join(
        f"<path d='M0 {y}H1200' stroke='{CYAN}' opacity='.08'/>" for y in range(0, 361, 48)
    )
    body += emblem(196, 180, 128)
    body += pixels("AUDIO-BUILD", 384, 92, 11.5, CYAN).replace("<path", "<path opacity='.3'")
    body += pixels("AUDIO-BUILD", 381, 89, 11.5, TEXT)
    body += pixels("MUSIC  SFX  SPEECH", 384, 208, 5, BLUE)
    status = (
        f"V{VERSION}  {len(PROVIDERS)} PROVIDERS  {len(COMMANDS)} COMMANDS  "
        f"{len(TOOLS)} MCP TOOLS"
    )
    body += f"<path d='M384 268H1140' stroke='{CYAN}' opacity='.35'/>"
    body += pixels(status, 384, 288, 2.7, GREEN)
    return svg(1200, 360, body, "audio-build: music, sound effects and speech")


def square() -> str:
    body = f"<rect width='512' height='512' rx='96' fill='{BG}'/>" + emblem(256, 256, 216)
    return svg(512, 512, body, "audio-build icon")


def badge(inner: str, label: str) -> str:
    body = hexagon(32, 32, 30, CYAN, 3, "#0b1428")
    style = f"fill='none' stroke='{GREEN}' stroke-width='3' stroke-linecap='round'"
    return svg(64, 64, body + f"<g {style} stroke-linejoin='round'>{inner}</g>", label)


BADGES = {
    "cli": "<path d='M18 23l10 9-10 9M33 42h13'/>",
    "mcp": "<circle cx='20' cy='32' r='5'/><circle cx='44' cy='21' r='5'/>"
    "<circle cx='44' cy='43' r='5'/><path d='M25 30l14-7M25 34l14 7'/>",
    "library": "<path d='M25 20l-10 12 10 12M39 20l10 12-10 12'/>",
    "core": "<circle cx='32' cy='32' r='8'/>"
    "<path d='M32 14v8M32 42v8M14 32h8M42 32h8'/>",
    "provider": "<path d='M16 27v10M24 20v24M32 15v34M40 22v20M48 28v8'/>",
}
BADGES["command"] = BADGES["cli"]
BADGES["tool"] = BADGES["mcp"]


def box(x: int, y: int, w: int, title: str, sub: str, color: str = CYAN) -> str:
    mid = x + w // 2
    return (
        f"<rect x='{x}' y='{y}' width='{w}' height='62' rx='10' fill='#0b1428' stroke='{color}'/>"
        f"<text x='{mid}' y='{y + 26}' fill='{TEXT}' font-size='15' {FONT}>{title}</text>"
        f"<text x='{mid}' y='{y + 46}' fill='{MUTED}' font-size='11' {FONT}>{sub}</text>"
    )


def arrow(x1: int, y1: int, x2: int, y2: int) -> str:
    return f"<path d='M{x1} {y1}L{x2} {y2}' stroke='{BLUE}' stroke-width='1.5' marker-end='url(#a)'/>"


HEAD = (
    "<defs><marker id='a' viewBox='0 0 8 8' refX='7' refY='4' markerWidth='7' markerHeight='7' "
    f"orient='auto'><path d='M0 0L8 4L0 8z' fill='{BLUE}'/></marker></defs>"
    f"<rect width='100%' height='100%' fill='{BG}'/>"
)


def architecture() -> str:
    body = HEAD
    surfaces = [
        (40, "CLI", "audio-build"),
        (340, "MCP server", "audio-build-mcp"),
        (640, "Python library", "audio_build"),
    ]
    for x, title, sub in surfaces:
        body += box(x, 20, 220, title, sub) + arrow(x + 110, 82, 450, 130)
    body += box(270, 132, 360, "Core", "route · budget · post-process · provenance", GREEN)
    nodes = [
        ("lyria", "music and song"),
        ("gemini-tts", "speech"),
        ("procedural", "offline sfx"),
        ("omni-sfx", "realistic foley"),
        ("lyria-vertex", "music, unverified"),
        ("fake", "tests"),
    ]
    for i, (name, sub) in enumerate(nodes):
        body += arrow(450, 194, 80 + i * 148, 248) + box(12 + i * 148, 250, 136, name, sub)
    return svg(900, 332, body, "Architecture overview")


def flow() -> str:
    body = HEAD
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
        body += box(x, y, 250, title, sub, GREEN if i in (2, 5) else CYAN)
        if i % 3:
            body += arrow(x - 50, y + 31, x - 2, y + 31)
    return svg(890, 212, body + arrow(745, 82, 145, 128), "Generate pipeline")


def files() -> dict[str, str]:
    """Every generated SVG, keyed by its path from the repository root."""
    art = {
        "docs/assets/logo.svg": banner(),
        "docs/assets/icon.svg": square(),
        "assets/logo.svg": square(),
        "docs/assets/diagrams/architecture.svg": architecture(),
        "docs/assets/diagrams/generate-flow.svg": flow(),
    }
    for name, inner in BADGES.items():
        art[f"docs/assets/icons/icon-{name}.svg"] = badge(inner, name)
    return art


if __name__ == "__main__":
    for path, content in files().items():
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(content, encoding="utf-8")
