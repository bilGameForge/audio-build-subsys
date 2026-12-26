"""Bound provider work at the manifest size limit without timing the machine."""

from unittest.mock import patch

import pytest

from audio_build import api


@pytest.mark.perf
@pytest.mark.parametrize("selected", [(), ("cue_0", "cue_499")])
def test_large_plan_estimates_once_per_selected_asset(tmp_path, selected):
    manifest = tmp_path / "audio.toml"
    manifest.write_text(
        'schema = 1\n[defaults]\nprovider = "procedural"\n'
        + "".join(
            f'[[asset]]\nid = "cue_{i}"\nkind = "sfx"\nprompt = "blip"\n' for i in range(500)
        ),
        encoding="utf-8",
    )
    session = api.Session.create(tmp_path)
    provider = session.registry.get("procedural")
    with patch.object(provider, "estimate", wraps=provider.estimate) as estimate:
        plan = api.plan(session, manifest, only=selected)
    assert len(plan.items) == 500
    expected = len(selected) or 500
    assert len(plan.to_build) == expected
    assert estimate.call_count == expected
