"""Paid output is never thrown away: live tests write to a permanent archive, not /tmp."""

import os
from datetime import datetime, timezone
from pathlib import Path

import pytest

_RUN = datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")


@pytest.fixture
def tmp_path(request):
    """Audio, sidecars, usage.jsonl and history.jsonl of one live test, kept for good."""
    base = os.environ.get("AUDIO_BUILD_LIVE_ARCHIVE") or "~/audio-build-samples"
    path = Path(base).expanduser() / _RUN / request.node.name
    path.mkdir(parents=True)
    return path
