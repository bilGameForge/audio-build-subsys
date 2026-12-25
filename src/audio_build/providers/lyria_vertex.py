"""Google Lyria 2 through Vertex AI, authenticated with ADC. Not yet verified live.

The request and response shapes follow the published `lyria-002:predict` REST API; see
research.md section 7. google-genai has no public method for that endpoint, so this calls its
request layer, which supplies ADC auth, the project URL and typed HTTP errors.
"""

from __future__ import annotations

import base64
import json
import os
import re
from collections.abc import Mapping
from contextlib import AbstractAsyncContextManager
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

from audio_build.config import load_config
from audio_build.errors import (
    AudioBuildError,
    ContentFiltered,
    MissingCredential,
    Unsupported,
    ValidationError,
)
from audio_build.models import (
    AudioRequest,
    Capabilities,
    CostEstimate,
    Health,
    Kind,
    RawAudio,
)
from audio_build.providers._gemini import map_error
from audio_build.providers.base import LiveSession, RunContext, mime_suffix, unusable

MODEL = "lyria-002"
PRICE_USD = 0.06  # list price per 30 s clip; not checked against a bill
DEFAULT_LOCATION = "us-central1"
_LOGIN_HINT = (
    "Run `gcloud auth application-default login` and check that the project has the "
    "Vertex AI API enabled"
)
# Both go into the request URL (the location into the host name), so keep them plain.
_PROJECT = re.compile(r"[a-z0-9][a-z0-9.:-]*")
_LOCATION = re.compile(r"[a-z0-9-]+")
_FILTER_WORDS = re.compile(r"blocked|safety|recitation|prohibited|responsible ai|sensitive", re.I)


class LyriaVertexProvider:
    id = "lyria-vertex"

    def __init__(
        self,
        *,
        transport: Any = None,
        credentials: Any = None,
        settings: Mapping[str, Any] | None = None,
        env: Mapping[str, str] | None = None,
    ) -> None:
        self._transport = transport  # tests replace the network, not the SDK
        self._credentials = credentials  # None: the SDK resolves ADC on first request
        self._settings = settings  # None: [providers.lyria-vertex] in config.toml
        self._env = env
        kinds: tuple[Kind, ...] = ("music", "ambience")  # instrumental only, so no song
        self._caps = Capabilities(
            kinds=frozenset(kinds),
            formats=frozenset({"wav"}),
            models={kind: (MODEL,) for kind in kinds},
            duration_s={kind: (1.0, 600.0) for kind in kinds},
            image_input=False,
            lyrics=False,
            seed=True,
            stems=False,
            realtime=False,
            offline=False,
            watermark="SynthID",
            license_ref="https://cloud.google.com/terms",
            auth="adc",
        )

    def capabilities(self) -> Capabilities:
        return self._caps

    def validate(self, req: AudioRequest) -> None:
        spec = req.spec
        if spec.kind not in self._caps.kinds:
            raise Unsupported(f"lyria-vertex has no {spec.kind} support", provider=self.id)
        if spec.images or spec.lyrics is not None or spec.instrumental is False:
            raise Unsupported(
                "lyria-vertex is instrumental only and takes no images or lyrics",
                hint="Use the lyria provider",
                provider=self.id,
            )
        if req.model is not None and req.model != MODEL:
            raise ValidationError(
                f"lyria-vertex cannot use model {req.model!r}",
                hint=f"Models: {MODEL}",
                provider=self.id,
            )
        if spec.provider_opts:
            raise ValidationError(
                "lyria-vertex takes no provider options: "
                f"{', '.join(sorted(spec.provider_opts))}",
                provider=self.id,
            )

    def estimate(self, req: AudioRequest) -> CostEstimate:
        return CostEstimate(usd=PRICE_USD * req.spec.variations, credits=None, basis="per_track")

    def generate(self, req: AudioRequest, ctx: RunContext) -> list[RawAudio]:
        self.validate(req)
        project, location = self._target()
        if not project:
            raise MissingCredential(
                "No Google Cloud project for lyria-vertex",
                hint="Set GOOGLE_CLOUD_PROJECT, or `project` under [providers.lyria-vertex]",
                provider=self.id,
            )
        client = self._client(project, location, ctx)
        results: list[RawAudio] = []
        filtered: list[str] = []
        stopped: str | None = None
        blocked: ContentFiltered | None = None
        # One track per request. Once one is paid for, return it rather than lose it.
        for index in range(req.spec.variations):
            try:
                response = client._api_client.request(
                    "post",
                    f"publishers/google/models/{MODEL}:predict",
                    self._body(req, index),
                )
                item = self._parse(req, json.loads(response.body or "{}"))
            except Exception as exc:  # the SDK boundary
                error = self._map_error(exc, ctx, client)
                if isinstance(error, ContentFiltered):
                    blocked = error
                    filtered.append(error.message)
                    continue
                if not results:
                    raise error from None  # the SDK error may echo the token
                stopped = f"stopped after {len(results)}: {error.message}"
                break
            if item is not None:
                results.append(item)
                if not item.data:  # a reply nobody can use would only be paid for again
                    break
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
        """Local checks only: no token is fetched and no credential file is opened."""
        try:
            project, _ = self._target()
        except AudioBuildError as exc:
            return Health(ok=False, configured=False, reason=exc.message)
        if not project:
            return Health(ok=False, configured=False, reason="GOOGLE_CLOUD_PROJECT is not set")
        if self._credentials is None and not _adc_file(self._environ()):
            return Health(
                ok=False,
                configured=False,
                reason="no Application Default Credentials file found",
            )
        return Health(ok=True, configured=True)

    def live(self, ctx: RunContext) -> AbstractAsyncContextManager[LiveSession]:
        raise Unsupported("lyria-vertex has no realtime support", provider=self.id)

    def _environ(self) -> Mapping[str, str]:
        return self._env if self._env is not None else os.environ

    def _target(self) -> tuple[str | None, str]:
        """Project and location: config first, then the environment."""
        settings = self._settings
        if settings is None:
            configured = load_config().providers.get(self.id)
            settings = configured.options if configured else {}
        env = self._environ()
        project = str(settings.get("project") or env.get("GOOGLE_CLOUD_PROJECT") or "")
        location = str(
            settings.get("location") or env.get("GOOGLE_CLOUD_LOCATION") or DEFAULT_LOCATION
        )
        if project and not _PROJECT.fullmatch(project):
            raise ValidationError(f"Invalid Google Cloud project {project!r}", provider=self.id)
        if not _LOCATION.fullmatch(location):
            raise ValidationError(f"Invalid Google Cloud location {location!r}", provider=self.id)
        return project or None, location

    def _client(self, project: str, location: str, ctx: RunContext) -> Any:
        from google import genai  # imported here so the package loads without the extra

        options: dict[str, Any] = {
            "api_version": "v1",
            "retry_options": {"attempts": 1},  # an SDK retry could bill twice
            "timeout": int(ctx.http_timeout_s * 1000),
        }
        if self._transport is not None:
            options["client_args"] = {"transport": self._transport}
        return genai.Client(
            vertexai=True,
            project=project,
            location=location,
            credentials=self._credentials,
            http_options=cast(Any, options),
        )

    def _body(self, req: AudioRequest, index: int) -> dict[str, object]:
        spec = req.spec
        parts = [spec.prompt]
        if spec.bpm:
            parts.append(f"Tempo: {spec.bpm} BPM.")
        if spec.key:
            parts.append(f"Key: {spec.key}.")
        instance: dict[str, object] = {"prompt": "\n".join(parts)}
        if spec.seed is not None:
            instance["seed"] = spec.seed + index  # one seed would repeat the same track
        return {"instances": [instance], "parameters": {}}

    def _parse(self, req: AudioRequest, body: Mapping[str, Any]) -> RawAudio | None:
        predictions = body.get("predictions") or []
        first: Mapping[str, Any] = predictions[0] if predictions else {}
        encoded = first.get("bytesBase64Encoded") or first.get("audioContent")
        if not encoded:
            reason = first.get("raiFilteredReason") or body.get("raiFilteredReason")
            if reason:
                raise ContentFiltered(
                    f"{self.id} blocked the request: {str(reason)[:500]}",
                    hint="Reword the prompt",
                    provider=self.id,
                )
            return None
        data = base64.b64decode(encoded)
        mime = first.get("mimeType") or "audio/wav"
        if mime not in ("audio/wav", "audio/x-wav"):  # paid for all the same: keep it
            odd = f"{self.id} returned {str(mime)[:100]!r}, which is not WAV"
            return unusable(data, mime_suffix(str(mime)), odd)
        seed = req.spec.seed
        note = "lyria-002 makes a fixed clip of about 30 s" if req.spec.duration_s else None
        return RawAudio(
            data=data,
            fmt="wav",
            sample_rate=None,
            channels=None,
            seed=seed,
            provider_meta={"note": note} if note else {},
        )

    def _map_error(self, exc: Exception, ctx: RunContext, client: Any) -> AudioBuildError:
        from google.auth import exceptions as auth_errors

        error = map_error(exc, ctx, provider=self.id)
        if error is not exc:
            # The secret source never sees the ADC token, so remove it here.
            token = getattr(client._api_client._credentials, "token", None)
            if token:
                error.message = error.message.replace(token, "<redacted>")
                error.args = (error.message,)
        if isinstance(exc, (auth_errors.DefaultCredentialsError, auth_errors.RefreshError)):
            return MissingCredential(error.message, hint=_LOGIN_HINT, provider=self.id)
        if getattr(exc, "code", None) == 400 and _FILTER_WORDS.search(error.message):
            blocked = ContentFiltered(error.message, hint="Reword the prompt", provider=self.id)
            blocked.may_bill = False
            return blocked
        if isinstance(error, MissingCredential):
            error.hint = _LOGIN_HINT
        elif error.hint and "AI Studio" in error.hint:
            error.hint = "It may still have been billed; check Cloud Billing before retrying"
        return error


def _adc_file(env: Mapping[str, str]) -> bool:
    """Whether an ADC file is where google-auth looks. A metadata server is not probed."""
    explicit = env.get("GOOGLE_APPLICATION_CREDENTIALS")
    if explicit:
        return Path(explicit).is_file()
    base = env.get("CLOUDSDK_CONFIG") or (
        Path(env.get("APPDATA", "")) / "gcloud" if os.name == "nt" else "~/.config/gcloud"
    )
    return (Path(base).expanduser() / "application_default_credentials.json").is_file()
