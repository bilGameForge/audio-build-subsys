"""LV9: one real Omni sound effect. Costs about $0.21. Run with AUDIO_BUILD_LIVE=1."""

import os

import pytest

from audio_build.core.generate import generate
from audio_build.core.usage import UsageLedger
from audio_build.models import AudioRequest, AudioSpec, OutputSpec

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.environ.get("AUDIO_BUILD_LIVE") != "1", reason="costs credits"),
]


def test_lv9_omni_sfx(tmp_path):
    request = AudioRequest(
        spec=AudioSpec(kind="sfx", prompt="Steady heavy rain on a window"),
        out=OutputSpec("rain", fmt="wav"),
        provider="omni-sfx",
        max_cost_usd=0.25,
    )
    [result] = generate(request, root=tmp_path, ledger=UsageLedger(tmp_path / "usage.jsonl"))
    assert result.provenance.provider == "omni-sfx" and result.duration_s > 2
