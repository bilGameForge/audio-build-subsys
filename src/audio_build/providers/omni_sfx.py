"""Realistic sound effects: Gemini Omni makes a short video and its audio track is kept.

Google has no audio-only effects model. The request and response shapes come from the
2026-12-10 spike (research.md, LV9); only a 3 s duration has been tried live.
"""

from __future__ import annotations

import base64
import math
import shutil
import tempfile
from contextlib import AbstractAsyncContextManager
from dataclasses import replace
from pathlib import Path
from typing import Any

from audio_build.core.audio import run_ffmpeg
from audio_build.errors import (
    ContentFiltered,
    PostProcessError,
    Unsupported,
    ValidationError,
)
from audio_build.models import AudioRequest, Capabilities, CostEstimate, Health, RawAudio
from audio_build.providers._gemini import KEY, make_client, map_error
from audio_build.providers.base import LiveSession, RunContext

MODEL = "gemini-omni-1.2-flash"
PRICE_USD_PER_S = 0.07  # 720p video output; 3 s measured about $0.21 on 2026-12-10
DURATION_S = (3.0, 15.0)
_MIN_TIMEOUT_S = 600.0  # one effect took 251 s; a timeout can lose a billed call


class OmniSfxProvider:
    id = "omni-sfx"

    def __init__(self, *, transport: Any = None) -> None:
        self._transport = transport  # tests replace the network, not the SDK
        self._caps = Capabilities(
            kinds=frozenset({"sfx"}),
            formats=frozenset({"wav"}),
            models={"sfx": (MODEL,)},
            duration_s={"sfx": DURATION_S},
            image_input=False,
            lyrics=False,
            seed=False,
            stems=False,
            realtime=False,
            offline=False,
            watermark="SynthID",
            license_ref="https://ai.google.dev/gemini-api/terms",
            auth="api_key",
        )

    def capabilities(self) -> Capabilities:
        return self._caps

    def validate(self, req: AudioRequest) -> None:
        spec = req.spec
        if spec.kind != "sfx":
            raise Unsupported(f"omni-sfx has no {spec.kind} support", provider=self.id)
        if spec.images or spec.lyrics is not None or spec.seed is not None:
            raise Unsupported("omni-sfx takes no images, lyrics or seed", provider=self.id)
        if req.model is not None and req.model != MODEL:
            raise ValidationError(
                f"omni-sfx cannot use model {req.model!r}",
                hint=f"Models: {MODEL}",
                provider=self.id,
            )
        if spec.provider_opts:
            raise ValidationError(
                f"omni-sfx takes no provider options: {', '.join(sorted(spec.provider_opts))}",
                provider=self.id,
            )
        low, high = DURATION_S
        if spec.duration_s is not None and not low <= spec.duration_s <= high:
            raise ValidationError(
                f"An omni-sfx effect must be {low:g} to {high:g} s", provider=self.id
            )
        if shutil.which("ffmpeg") is None:  # checked before paying for a video
            raise PostProcessError(
                "ffmpeg is required to take the audio from the video",
                code="ffmpeg_missing",
                hint="Install ffmpeg",
            )

    def estimate(self, req: AudioRequest) -> CostEstimate:
        usd = PRICE_USD_PER_S * _seconds(req) * req.spec.variations
        return CostEstimate(usd=usd, credits=None, basis="per_second")

    def generate(self, req: AudioRequest, ctx: RunContext) -> list[RawAudio]:
        self.validate(req)
        key = ctx.secrets.get(KEY, provider=self.id).reveal()
        client = make_client(key, self._transport)
        body: dict[str, Any] = {
            "model": MODEL,
            "input": f"{req.spec.prompt}\nOnly the sound effect: no music and no speech.",
            "response_format": {
                "type": "video",
                "duration": f"{_seconds(req)}s",
                "resolution": "720p",
            },
            "store": False,
        }
        results: list[RawAudio] = []
        filtered: list[str] = []
        stopped: str | None = None
        blocked: ContentFiltered | None = None
        # One video per request. Once one is paid for, return it rather than lose it.
        for _ in range(req.spec.variations):
            try:
                response: Any = client.interactions.create(
                    timeout=max(ctx.http_timeout_s, _MIN_TIMEOUT_S), **body
                )
                item = _parse(response)
            except Exception as exc:  # the SDK boundary
                error = map_error(exc, ctx, provider=self.id)
                if isinstance(error, ContentFiltered):
                    blocked = error
                    filtered.append(error.message)
                    continue
                if not results:
                    raise error from None  # the SDK error may echo the key
                stopped = f"stopped after {len(results)}: {error.message}"
                break
            if item is not None:
                results.append(item)
        if not results:
            if blocked is not None:
                raise blocked from None
            return []
        if filtered or stopped:
            last = results[-1]
            meta = dict(last.provider_meta)
            if stopped:
                meta["note"] = "; ".join(filter(None, [meta.get("note"), stopped]))
            results[-1] = replace(last, filtered=tuple(filtered), provider_meta=meta)
        return results

    def health(self, ctx: RunContext) -> Health:
        if not ctx.secrets.has(KEY):
            return Health(ok=False, configured=False, reason=f"{KEY} is not set")
        if shutil.which("ffmpeg") is None:
            return Health(ok=False, configured=True, reason="ffmpeg is not installed")
        return Health(ok=True, configured=True)

    def live(self, ctx: RunContext) -> AbstractAsyncContextManager[LiveSession]:
        raise Unsupported("omni-sfx has no realtime support", provider=self.id)


def _seconds(req: AudioRequest) -> int:
    return math.ceil(req.spec.duration_s or DURATION_S[0])


def _parse(response: Any) -> RawAudio | None:
    """The audio track of the video. The video, paid for too, rides along as `source`."""
    video = response.output_video
    if video is None or not (video.data or video.uri):
        return None
    if not video.data:  # keep the address: it is all we got for the money
        return _silent((video.uri.encode(), "uri"), f"omni-sfx returned a link: {video.uri}")
    source = (base64.b64decode(video.data), "mp4")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path, wav = Path(tmp) / "effect.mp4", Path(tmp) / "effect.wav"
            path.write_bytes(source[0])
            run_ffmpeg(path, wav, ["-c:a", "pcm_s16le"])
            data = wav.read_bytes()
    except (PostProcessError, OSError):
        return _silent(source, "omni-sfx returned a video with no usable audio track")
    return RawAudio(data=data, fmt="wav", sample_rate=None, channels=None, source=source)


def _silent(source: tuple[bytes, str], note: str) -> RawAudio:
    """No audio, but something paid for: generate() keeps `source` and records the call."""
    return RawAudio(
        data=b"",
        fmt="wav",
        sample_rate=None,
        channels=None,
        source=source,
        provider_meta={"note": note},
    )
