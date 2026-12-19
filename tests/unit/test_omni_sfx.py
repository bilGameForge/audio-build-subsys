"""omni-sfx: request shape, audio extraction and keeping everything that was paid for."""

import base64
import json
import shutil
import subprocess
from pathlib import Path

import pytest

pytest.importorskip("google.genai")  # the sfx extra needs Python 3.11+
httpx2 = pytest.importorskip("httpx2")
if shutil.which("ffmpeg") is None:
    pytest.skip("ffmpeg is needed", allow_module_level=True)

from audio_build.core.generate import generate  # noqa: E402
from audio_build.core.usage import UsageLedger  # noqa: E402
from audio_build.errors import NoAudioReturned, ValidationError  # noqa: E402
from audio_build.models import AudioRequest, AudioSpec, OutputSpec  # noqa: E402
from audio_build.providers.base import RunContext  # noqa: E402
from audio_build.providers.omni_sfx import MODEL, OmniSfxProvider  # noqa: E402
from audio_build.providers.registry import default_registry  # noqa: E402
from audio_build.secrets import SecretSource  # noqa: E402


def video(tmp_path, *, audio=True):
    path = tmp_path / "v.mp4"
    sound = ["-f", "lavfi", "-i", "sine=duration=0.5"] if audio else []
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=32x32:d=0.5", *sound,
         "-shortest", str(path)],
        check=True,
    )
    return path.read_bytes()


class Network:
    def __init__(self, data):
        self.data, self.sent = data, []

    def provider(self):
        return OmniSfxProvider(transport=httpx2.MockTransport(self._handle))

    def _handle(self, request):
        self.sent.append(json.loads(request.content))
        part = {"type": "video", "mime_type": "video/mp4",
                "data": base64.b64encode(self.data).decode()}
        return httpx2.Response(200, json={
            "id": "", "status": "completed", "object": "interaction", "model": MODEL,
            "steps": [{"type": "model_output", "content": [part]}],
        })


@pytest.fixture
def ctx(tmp_path):
    return RunContext(
        secrets=SecretSource(env={"GEMINI_API_KEY": "k"}, credentials_path=tmp_path / "x")
    )


def request(**spec):
    return AudioRequest(
        spec=AudioSpec(kind="sfx", prompt="a heavy door slams", **spec),
        out=OutputSpec("door", fmt="wav"),
        provider="omni-sfx",
    )


def run(tmp_path, ctx, net, req):
    registry = default_registry(entry_points=())
    registry._instances["omni-sfx"] = net.provider()
    ledger = UsageLedger(tmp_path / "ledger" / "usage.jsonl")
    return generate(req, registry=registry, ctx=ctx, root=tmp_path / "out", ledger=ledger)


def ledger_line(tmp_path):
    [line] = (tmp_path / "ledger" / "usage.jsonl").read_text().splitlines()
    return json.loads(line)


def test_audio_is_extracted_and_the_video_kept(tmp_path, ctx):
    data = video(tmp_path)
    net = Network(data)
    [result] = run(tmp_path, ctx, net, request(duration_s=4.2))
    assert net.sent[0]["response_format"] == {
        "type": "video", "duration": "5s", "resolution": "720p"
    }
    assert net.sent[0]["store"] is False
    assert result.fmt == "wav" and result.duration_s == pytest.approx(0.5, abs=0.1)
    entry = ledger_line(tmp_path)
    assert entry["usd"] == pytest.approx(0.35) and entry["outcome"] == "ok"
    assert [Path(p).read_bytes() for p in entry["sources"]] == [data]
    assert Path(entry["audio"][0]).suffix == ".wav"


def test_a_video_without_sound_is_still_kept_and_recorded(tmp_path, ctx):
    data = video(tmp_path, audio=False)
    with pytest.raises(NoAudioReturned, match="no usable audio"):
        run(tmp_path, ctx, Network(data), request())
    entry = ledger_line(tmp_path)
    assert entry["outcome"] == "no_audio" and entry["usd"] == pytest.approx(0.21)
    assert Path(entry["sources"][0]).read_bytes() == data


@pytest.mark.parametrize("seconds", [1.0, 16.0])
def test_bad_durations_are_refused_before_spending(tmp_path, ctx, seconds):
    net = Network(b"")
    with pytest.raises(ValidationError):
        run(tmp_path, ctx, net, request(duration_s=seconds))
    assert net.sent == []


def test_sfx_still_routes_to_the_free_synth(tmp_path, ctx):
    req = AudioRequest(spec=AudioSpec(kind="sfx", prompt="coin"), out=OutputSpec("c"))
    [result] = generate(
        req, ctx=ctx, root=tmp_path, ledger=UsageLedger(tmp_path / "usage.jsonl")
    )
    assert result.provenance.provider == "procedural"
