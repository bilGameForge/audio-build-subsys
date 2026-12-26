"""Regenerate docs/index.html: `python3 site-src/gen_index.py` from the repository root."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "bilGameForge/audio-build-subsys"
VERSION = "0.1.0"

PROVIDERS = [
    ("lyria", "Song, music, stinger and ambience with Google Lyria (paid)."),
    ("gemini-tts", "Speech with Gemini text-to-speech (paid)."),
    ("procedural", "Retro sound effects, offline and free."),
    ("omni-sfx", "Realistic foley from Gemini Omni (paid, needs ffmpeg)."),
    ("lyria-vertex", "Instrumental music on Vertex AI. Not verified live."),
    ("fake", "Offline stand-in for tests and dry runs."),
]
COMMANDS = [
    ("gen", "Generate audio of any kind."),
    ("ambience", "Generate ambience."),
    ("music", "Generate music."),
    ("sfx", "Generate a sound effect."),
    ("song", "Generate a song."),
    ("speech", "Generate speech."),
    ("stinger", "Generate a short jingle."),
    ("process", "Normalize, trim, loop or convert a file."),
    ("probe", "Measure a file."),
    ("plan", "Preview a manifest build for free."),
    ("build", "Build a manifest."),
    ("draft", "Draft a music prompt (paid)."),
    ("review", "Judge a file against its brief (paid)."),
    ("providers", "List providers and readiness."),
    ("doctor", "Check the local setup."),
    ("usage", "Show this month's spend."),
    ("init", "Write a starter audio.toml and MCP snippet."),
]
TOOLS = [
    ("generate_audio", "Generate audio of any kind."),
    ("process_audio", "Normalize, trim, loop or convert."),
    ("plan_audio_build", "Preview a manifest build."),
    ("run_audio_build", "Build a manifest; spending needs confirm=true."),
    ("draft_music_prompt", "Expand an idea into a prompt (paid)."),
    ("review_audio", "Judge a file against its brief (paid)."),
    ("probe_audio", "Measure a file."),
    ("list_audio_providers", "List providers and readiness."),
    ("audio_usage", "Recorded spend for a month."),
]
DOCS = [
    ("README.md", "All docs"),
    ("purpose.md", "Purpose"),
    ("quickstart.md", "Quickstart"),
    ("how-to.md", "How-to"),
    ("providers.md", "Providers"),
    ("subsystems/manifest-builds.md", "Manifest builds"),
    ("licensing.md", "Licensing"),
    ("running.md", "Running"),
    ("architecture.md", "Architecture"),
    ("subsystems/generation.md", "Generation"),
    ("subsystems/records-and-costs.md", "Records and costs"),
    ("subsystems/security.md", "Security"),
    ("subsystems/mcp-server.md", "MCP server"),
    ("setup-checklist.md", "Setup checklist"),
    ("ultra-plan.md", "Ultra credits"),
    ("developer.md", "Developer guide"),
    ("subsystems/python-api.md", "Python API"),
    ("TESTING.md", "Testing"),
]
SUBSYSTEMS = [
    ("cli", "CLI"),
    ("mcp", "MCP server"),
    ("library", "Python library"),
    ("core", "Core"),
    ("provider", "Providers"),
]
RECIPES = [
    f"git clone https://github.com/{REPO}\ncd audio-build-subsys\nuv sync",
    "uv run audio-build sfx blip --out click.wav",
    "uv run audio-build plan examples/audio.toml",
]


def page() -> str:
    catalog = [
        [category, name, text]
        for category, rows in (("provider", PROVIDERS), ("command", COMMANDS), ("tool", TOOLS))
        for name, text in rows
    ]
    recipes = "".join(
        f'<div class="recipe"><pre><code>{html.escape(r)}</code></pre>'
        "<button type=button data-copy>Copy</button></div>"
        for r in RECIPES
    )
    cards = "".join(
        f'<div class="card"><button type=button data-md="{path}">{title}</button> '
        f'<a href="{path}" download>raw</a></div>'
        for path, title in DOCS
    )
    badges = "".join(
        f'<span><img src="assets/icons/icon-{name}.svg" alt="" width="40" height="40">{label}</span>'
        for name, label in SUBSYSTEMS
    )
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>audio-build</title>
<meta property="og:title" content="audio-build">
<meta property="og:description" content="Multi-provider AI audio toolkit for coding agents and humans">
<meta property="og:image" content="https://bilgameforge.github.io/audio-build-subsys/assets/logo.png">
<link rel="icon" type="image/svg+xml" href="assets/icon.svg">
<link rel="stylesheet" href="assets/css/github-markdown-dark.css">
<link rel="stylesheet" href="assets/css/hljs.css">
<link rel="stylesheet" href="assets/css/katex.min.css">
<link rel="stylesheet" href="assets/css/site.css">
</head>
<body>
<main>
<header class="hero">
<img src="assets/logo.svg" alt="audio-build" width="1200" height="360">
<p>Music, sound effects and speech for your project, from a CLI, an MCP server or Python.</p>
<p class="stats"><span>v{VERSION}</span><span>{len(PROVIDERS)} providers</span>
<span>{len(COMMANDS)} commands</span><span>{len(TOOLS)} MCP tools</span></p>
<p><a class="btn" href="https://github.com/{REPO}">GitHub</a>
<a class="btn" href="?doc=quickstart.md">Quickstart</a></p>
</header>
<section id="start"><h2>Quickstart</h2>{recipes}</section>
<section><h2>How it works</h2>
<p class="subsystems">{badges}</p>
<figure><a href="assets/diagrams/architecture.svg"><img src="assets/diagrams/architecture.svg" alt="CLI, MCP server and library share one core, which calls the providers"></a>
<figcaption>Three surfaces, one core, pluggable providers. Click to enlarge.</figcaption></figure>
<figure><a href="assets/diagrams/generate-flow.svg"><img src="assets/diagrams/generate-flow.svg" alt="Route, reserve budget, call, finish, save, archive"></a>
<figcaption>What one generation does, including the record it leaves.</figcaption></figure>
</section>
<section><h2>Explore</h2>
<input id="search" type="search" placeholder="Search providers, commands and tools" aria-label="Search">
<p><button type=button data-cat="all" aria-pressed="true">All</button>
<button type=button data-cat="provider" aria-pressed="false">Providers</button>
<button type=button data-cat="command" aria-pressed="false">Commands</button>
<button type=button data-cat="tool" aria-pressed="false">MCP tools</button></p>
<div id="caps" class="grid"></div>
</section>
<section><h2>Documentation</h2><div class="grid">{cards}</div></section>
<section id="md-viewer" hidden data-repo="{REPO}" data-branch="main" data-docs-root="docs/">
<header class="md-toolbar"><strong id="md-title"></strong>
<a id="md-raw" target="_blank" rel="noopener">View raw</a>
<a id="md-download" download>Download .md</a>
<a id="md-github" target="_blank" rel="noopener">View on GitHub</a>
<button id="md-copy" type="button">Copy Markdown</button></header>
<nav id="md-toc" aria-label="On this page"></nav>
<article id="md-body" class="markdown-body"></article>
</section>
</main>
<script type="application/json" id="catalog">{json.dumps(catalog)}</script>
<script src="assets/js/site.js"></script>
<script type="module" src="assets/js/md-viewer.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    (ROOT / "docs" / "index.html").write_text(page(), encoding="utf-8")
