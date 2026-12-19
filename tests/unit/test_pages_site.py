"""The GitHub Pages site under docs/ stays in step with the code."""

import contextlib
import json
import re
import runpy
import sys
from pathlib import Path

from audio_build.cli import main
from audio_build.providers.registry import default_registry

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
HTML = (DOCS / "index.html").read_text(encoding="utf-8")


def _names(category: str) -> set[str]:
    match = re.search(r'id="catalog">(.*?)</script>', HTML, re.S)
    assert match
    return {name for cat, name, _ in json.loads(match.group(1)) if cat == category}


def test_local_links_resolve() -> None:
    assert (DOCS / ".nojekyll").exists()
    links = re.findall(r'(?:src|href|data-md)="([^"#?]+)"', HTML)
    assert "assets/js/md-viewer.js" in links
    for link in links:
        if not link.startswith(("http://", "https://")):
            assert (DOCS / link).exists(), link


def test_providers_match_registry() -> None:
    assert _names("provider") == set(default_registry(entry_points=()).ids())


def test_commands_match_cli(capsys) -> None:
    with contextlib.suppress(SystemExit):
        main(["--help"])
    listed = re.search(r"\{([a-z,]+)\}", capsys.readouterr().out)
    assert listed
    assert _names("command") == set(listed.group(1).split(","))


def test_tools_match_mcp_server() -> None:
    source = (ROOT / "src/audio_build/mcp_server.py").read_text(encoding="utf-8")
    tools = re.findall(r"@server\.tool\(.*\)\s+(?:async )?def (\w+)", source)
    assert _names("tool") == set(tools)


def test_version_matches_project() -> None:
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    version = re.search(r'^version = "(.+)"', project, re.M)
    assert version and f"<span>v{version.group(1)}</span>" in HTML


def test_art_matches_generator(monkeypatch) -> None:
    monkeypatch.setattr(sys, "path", [str(ROOT / "site-src"), *sys.path])
    for path, content in runpy.run_path(str(ROOT / "site-src/gen_art.py"))["files"]().items():
        assert (ROOT / path).read_text(encoding="utf-8") == content, path


def _pages() -> list[Path]:
    return [ROOT / "README.md", *sorted(DOCS.rglob("*.md"))]


def test_markdown_links_resolve() -> None:
    for page in _pages():
        for link in re.findall(r"\]\(([^)\s#]+)", page.read_text(encoding="utf-8")):
            if not link.startswith(("http://", "https://", "mailto:")):
                assert (page.parent / link).exists(), f"{page.name}: {link}"


def test_every_doc_is_in_the_hub() -> None:
    hub = set(re.findall(r'data-md="([^"]+)"', HTML))
    docs = {p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*.md")}
    assert docs - hub == {"CHECKPOINT.md"}


def test_embedded_diagrams_match_sources() -> None:
    blocks = {
        block
        for page in _pages()
        for block in re.findall(r"```mermaid\n(.*?)```", page.read_text(encoding="utf-8"), re.S)
    }
    for source in (DOCS / "diagrams").glob("*.mmd"):
        assert source.read_text(encoding="utf-8") in blocks, source.name
