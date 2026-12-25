"""Lyria on Vertex AI: request shape, parsing and auth errors, over the real SDK."""

import base64
import json

import pytest

pytest.importorskip("google.genai")  # the vertex extra needs Python 3.11+
httpx2 = pytest.importorskip("httpx2")

from google.oauth2.credentials import Credentials  # noqa: E402

from audio_build.errors import (  # noqa: E402
    ContentFiltered,
    MissingCredential,
    ProviderError,
    Unsupported,
    ValidationError,
)
from audio_build.models import AudioRequest, AudioSpec, OutputSpec  # noqa: E402
from audio_build.providers.base import RunContext  # noqa: E402
from audio_build.providers.lyria_vertex import LyriaVertexProvider  # noqa: E402
from audio_build.secrets import SecretSource  # noqa: E402

OK = (200, {"predictions": [{"bytesBase64Encoded": base64.b64encode(b"RIFF").decode()}]})


class Network:
    def __init__(self, *replies):
        self.replies, self.sent, self.requests = list(replies), [], []

    def provider(self, settings=None, env=None):
        return LyriaVertexProvider(
            transport=httpx2.MockTransport(self._handle),
            credentials=Credentials(token="tok"),
            settings=settings or {},
            env={"GOOGLE_CLOUD_PROJECT": "proj-1"} if env is None else env,
        )

    def _handle(self, request):
        self.requests.append(request)
        self.sent.append(json.loads(request.content))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return httpx2.Response(reply[0], json=reply[1])


@pytest.fixture
def ctx(tmp_path):
    return RunContext(secrets=SecretSource(env={}, credentials_path=tmp_path / "x"))


def request(kind="music", model=None, **spec):
    return AudioRequest(
        spec=AudioSpec(kind=kind, prompt="calm theme", **spec),
        out=OutputSpec("a"),
        model=model,
    )


def test_request_goes_to_the_project_predict_endpoint_with_adc(ctx):
    net = Network(OK, OK)
    results = net.provider().generate(request(bpm=80, seed=7, variations=2), ctx)
    url = str(net.requests[0].url)
    assert url == (
        "https://us-central1-aiplatform.googleapis.com/v1/projects/proj-1/locations/"
        "us-central1/publishers/google/models/lyria-002:predict"
    )
    assert net.requests[0].headers["authorization"] == "Bearer tok"
    assert net.sent[0]["instances"] == [{"prompt": "calm theme\nTempo: 80 BPM.", "seed": 7}]
    assert net.sent[1]["instances"][0]["seed"] == 8
    assert [(r.data, r.fmt) for r in results] == [(b"RIFF", "wav")] * 2


def test_config_wins_over_the_environment(ctx):
    net = Network(OK)
    net.provider({"project": "other", "location": "europe-west4"}).generate(request(), ctx)
    assert "/projects/other/locations/europe-west4/" in str(net.requests[0].url)


@pytest.mark.parametrize("settings", [{"location": "evil.example/x"}, {"project": "a/b"}])
def test_values_that_would_change_the_url_are_refused(ctx, settings):
    net = Network()
    with pytest.raises(ValidationError):
        net.provider(settings).generate(request(), ctx)
    assert net.sent == []


def test_no_project_is_a_missing_credential(ctx):
    provider = Network().provider(env={})
    assert not provider.health(ctx).configured
    with pytest.raises(MissingCredential, match="project"):
        provider.generate(request(), ctx)


def test_health_needs_an_adc_file(ctx, tmp_path):
    env = {"GOOGLE_CLOUD_PROJECT": "p", "CLOUDSDK_CONFIG": str(tmp_path)}
    provider = LyriaVertexProvider(settings={}, env=env)
    assert not provider.health(ctx).configured
    (tmp_path / "application_default_credentials.json").write_text("{}")
    assert provider.health(ctx).ok


def test_missing_adc_at_request_time(ctx, monkeypatch):
    import google.auth
    from google.auth.exceptions import DefaultCredentialsError

    def no_adc(**_):
        raise DefaultCredentialsError("none found")

    monkeypatch.setattr(google.auth, "default", no_adc)
    provider = LyriaVertexProvider(settings={"project": "p"}, env={})
    with pytest.raises(MissingCredential) as exc:
        provider.generate(request(), ctx)
    assert "application-default login" in exc.value.hint


def test_a_filtered_200_is_content_filtered(ctx):
    net = Network((200, {"predictions": [{"raiFilteredReason": "artist name"}]}))
    with pytest.raises(ContentFiltered, match="artist name"):
        net.provider().generate(request(), ctx)


def test_an_empty_200_returns_nothing(ctx):
    assert Network((200, {})).provider().generate(request(), ctx) == []


def test_an_unexpected_audio_type_is_kept_not_used(ctx):
    odd = {"bytesBase64Encoded": base64.b64encode(b"OggS").decode(), "mimeType": "audio/ogg"}
    net = Network((200, {"predictions": [odd]}), OK)
    [item] = net.provider().generate(request(variations=2), ctx)
    assert item.data == b"" and item.source == (b"OggS", "ogg")
    assert "audio/ogg" in item.provider_meta["note"]
    assert len(net.sent) == 1  # the same answer is not paid for twice


def test_a_dropped_request_is_never_resent(ctx):
    net = Network(httpx2.ReadTimeout("slow"))
    with pytest.raises(ProviderError) as exc:
        net.provider().generate(request(), ctx)
    assert len(net.sent) == 1 and not exc.value.retryable
    assert "Cloud Billing" in exc.value.hint


def test_paid_tracks_survive_a_later_failure(ctx):
    net = Network(OK, (500, {"error": {"message": "boom"}}))
    results = net.provider().generate(request(variations=3), ctx)
    assert len(results) == 1 and len(net.sent) == 2
    assert "stopped after 1" in results[0].provider_meta["note"]


@pytest.mark.parametrize(
    "bad",
    [
        request("song"),
        request(instrumental=False),
        request(model="lyria-9"),
        request(provider_opts={"x": 1}),
    ],
    ids=["song", "vocals", "model", "options"],
)
def test_bad_requests_are_refused_before_spending(ctx, bad):
    net = Network()
    with pytest.raises((Unsupported, ValidationError)):
        net.provider().generate(bad, ctx)
    assert net.sent == []


def test_estimate_is_per_track():
    estimate = LyriaVertexProvider().estimate(request(variations=3))
    assert (estimate.usd, estimate.basis) == (pytest.approx(0.18), "per_track")
