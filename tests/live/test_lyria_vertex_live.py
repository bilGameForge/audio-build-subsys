"""LV5: one real Vertex Lyria track. Costs about $0.06. Run with AUDIO_BUILD_LIVE=1."""

import os

import pytest

from audio_build.core.generate import generate
from audio_build.core.usage import UsageLedger
from audio_build.models import AudioRequest, AudioSpec, OutputSpec
from audio_build.providers.base import RunContext
from audio_build.providers.lyria_vertex import LyriaVertexProvider
from audio_build.secrets import SecretSource

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.environ.get("AUDIO_BUILD_LIVE") != "1", reason="costs credits"),
]


def test_lv5_lyria_vertex(tmp_path):
    health = LyriaVertexProvider().health(RunContext(secrets=SecretSource()))
    if not health.configured:
        pytest.skip(f"no ADC setup: {health.reason}")
    request = AudioRequest(
        spec=AudioSpec(kind="music", prompt="An original gentle marimba motif for a puzzle game."),
        out=OutputSpec("out", fmt="wav"),
        provider="lyria-vertex",
        max_cost_usd=0.10,
    )
    [result] = generate(request, root=tmp_path, ledger=UsageLedger(tmp_path / "usage.json"))
    assert result.provenance.provider == "lyria-vertex" and result.fmt == "wav"
    assert result.duration_s > 20
