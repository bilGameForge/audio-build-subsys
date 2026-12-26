"""Exercise the CLI in a fresh interpreter with no credentials or paid calls."""

import json
import subprocess
import sys

import pytest


@pytest.mark.smoke
def test_offline_plan_from_path_with_spaces(tmp_path):
    project = tmp_path / "Café Game"
    project.mkdir()
    manifest = project / "audio.toml"
    manifest.write_text(
        'schema = 1\noutput_root = "Game Audio"\n'
        '[[asset]]\nid = "click"\nkind = "sfx"\nprompt = "click"\nprovider = "procedural"\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "audio_build.cli", "plan", str(manifest), "--json"],
        capture_output=True,
        check=True,
        timeout=30,
    )
    plan = json.loads(result.stdout)
    assert plan["to_build"] == 1
    assert plan["estimated_usd"] == 0
    assert plan["assets"][0]["files"] == ["sfx/click.wav"]
    assert not (project / "Game Audio").exists()
