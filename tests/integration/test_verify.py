"""Exercise the verification wrapper with the system Bash (3.2 on macOS)."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "verify.sh"


@pytest.mark.skipif(not Path("/bin/bash").exists(), reason="requires Bash")
@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ([], ["-m", "not perf and not stress and not live"]),
        (["--tier", "all"], ["-m", "not live"]),
        (["--tier", "unit"], ["tests/unit"]),
        (["--tier", "unit", "--provider", "fake or lyria"], ["tests/unit", "-k", "fake or lyria"]),
    ],
)
def test_verify_forwards_pytest_arguments(tmp_path, options, expected):
    uv = tmp_path / "uv"
    uv.write_text('#!/bin/sh\nif [ "$4" = pytest ]; then shift 4; printf "%s\\n" "$@"; fi\n')
    uv.chmod(0o755)
    result = subprocess.run(
        ["/bin/bash", str(SCRIPT), *options],
        env={**os.environ, "PATH": f"{tmp_path}:/usr/bin:/bin", "AUDIO_BUILD_LIVE": "0"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.splitlines() == expected
