"""Route, check, generate, process and save. Refusals happen before spending."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any

from audio_build.config import AppConfig, load_config
from audio_build.core.budget import Budget
from audio_build.core.images import load_image
from audio_build.core.paths import OutputRoot, atomic_write, sidecar_path
from audio_build.core.post import finish
from audio_build.core.provenance import build_provenance, request_sha256
from audio_build.core.router import route
from audio_build.core.usage import UsageLedger
from audio_build.errors import (
    AudioBuildError,
    FileExists,
    NoAudioReturned,
    PostProcessError,
    ProviderError,
    Unsupported,
    ValidationError,
)
from audio_build.models import (
    AudioFormat,
    AudioRequest,
    AudioResult,
    CostEstimate,
    Provenance,
    RawAudio,
)
from audio_build.providers.base import BudgetProtocol, Provider, RunContext
from audio_build.providers.registry import ProviderRegistry, default_registry
from audio_build.secrets import SecretSource

_RETRY_COST = CostEstimate(usd=0.0, credits=None, basis="free")  # counts the call only
_process_budget: Budget | None = None


def generate(
    req: AudioRequest,
    *,
    registry: ProviderRegistry | None = None,
    root: Path | str | None = None,
    ctx: RunContext | None = None,
    config: AppConfig | None = None,
    ledger: UsageLedger | None = None,
    owned_paths: frozenset[Path] | None = None,
) -> list[AudioResult]:
    """Generate the request's audio under `root` (default: the working directory)."""
    config = config or load_config()
    registry = registry or default_registry()
    ctx = ctx or RunContext(secrets=SecretSource())
    budget = ctx.budget or shared_budget(config)
    ledger = ledger or UsageLedger()

    _refuse_unimplemented(req)
    chosen = route(req, registry, config, ctx)
    provider = chosen.provider
    caps = provider.capabilities()
    # The provider is asked for a format it has; post-processing converts the rest.
    native: AudioFormat = req.out.fmt
    if native not in caps.formats:
        native = "wav" if "wav" in caps.formats else min(caps.formats)
    needs_ffmpeg = {req.out.fmt, native} != {"wav"} or req.out.sample_rate is not None
    if needs_ffmpeg and shutil.which("ffmpeg") is None:
        raise PostProcessError(
            f"ffmpeg is required for {req.out.fmt} output and resampling",
            code="ffmpeg_missing",
            hint="Install ffmpeg",
        )
    model = req.model or caps.models.get(req.spec.kind, ("unspecified",))[0]
    images = [hashlib.sha256(load_image(i)[1]).hexdigest() for i in req.spec.images]
    digest = request_sha256(req, provider=provider.id, model=model, image_hashes=images)
    output_root = OutputRoot(root if root is not None else Path.cwd())
    targets, replaceable = _targets(req, output_root, owned_paths)

    estimate = provider.estimate(req)
    budget.check_and_reserve(estimate, max_cost_usd=req.max_cost_usd, calls=req.spec.variations)
    asked = replace(req, out=replace(req.out, fmt=native))
    paid = estimate.basis != "free"
    call = _PaidCall(ledger, provider.id, model, estimate, req, images, ctx) if paid else None
    raws = _call(provider, asked, ctx, budget, call)

    warnings = [chosen.reason]
    kept: list[dict[str, str]] = [{} for _ in raws]
    if call is not None:
        kept = call.returned(raws, warnings)

    pairs = zip(targets, raws, kept, strict=False)
    usable = [(target, raw, saved) for target, raw, saved in pairs if raw.data]
    unused = _unused(raws, kept)
    if not usable:
        message = "; ".join([f"{provider.id} returned no audio", *unused])
        raise NoAudioReturned(ctx.secrets.redact(message), provider=provider.id)
    if len(usable) < len(targets):
        warnings.append(f"{provider.id} returned {len(usable)} of {len(targets)} variations")
        warnings.extend(unused)
    for _, raw, _ in usable:
        if raw.fmt not in (native, "wav"):  # WAV converts to anything, and it was paid for
            raise ProviderError(
                f"{provider.id} returned {raw.fmt}, not {native}",
                code="format_mismatch",
                provider=provider.id,
            )
    loop, bpm = req.spec.loopable, req.spec.bpm
    finished = [
        (target, raw, saved, finish(raw.data, raw.fmt, req.out, loopable=loop, bpm=bpm))
        for target, raw, saved in usable
    ]

    cost = _per_file(estimate, len(finished))
    results = []
    for target, raw, saved, done in finished:
        info = done.info
        notes = [*warnings, *(f"filtered: {reason}" for reason in raw.filtered), *done.warnings]
        if note := raw.provider_meta.get("note"):
            notes.append(str(note))
        if info.clipped:
            notes.append("audio is clipped at full scale")
        provenance = build_provenance(
            req,
            raw,
            caps,
            provider=provider.id,
            model=model,
            digest=digest,
            cost=cost,
            timestamp=ctx.clock(),
            post_chain=done.chain,
        )
        result = AudioResult(
            path=target,
            fmt=info.fmt,
            duration_s=info.duration_s,
            sample_rate=info.sample_rate,
            channels=info.channels,
            peak_dbfs=info.peak_dbfs,
            loudness_lufs=done.loudness_lufs,
            clipped=info.clipped,
            provenance=_redacted(provenance, ctx.secrets),
            sidecar=sidecar_path(target),
            warnings=tuple(ctx.secrets.redact(n) for n in notes),
        )
        save(result, done.data, overwrite=target in replaceable)
        results.append(archived(result, ledger, **saved))
    return results


def shared_budget(config: AppConfig) -> Budget:
    """One call budget per process, so a looping agent cannot reset it (G6)."""
    global _process_budget
    if _process_budget is None:
        _process_budget = Budget(max_calls=config.max_calls)
    return _process_budget


def _refuse_unimplemented(req: AudioRequest) -> None:
    asked = {
        "draft": req.spec.draft,
        "review": req.spec.review,
    }
    names = [name for name, wanted in asked.items() if wanted]
    if names:
        raise Unsupported(f"Not available yet: {', '.join(names)}")


def target_names(out_path: str, variations: int) -> list[str]:
    """The relative output names for a request: `a.wav`, or `a_1.wav` ... for variations."""
    if variations == 1:
        return [out_path]
    if out_path.endswith(("/", os.sep)):
        raise ValidationError(f"Output path must name a file: {out_path!r}")
    base, ext = os.path.splitext(out_path)
    return [f"{base}_{index}{ext}" for index in range(1, variations + 1)]


def _targets(
    req: AudioRequest, root: OutputRoot, owned_paths: frozenset[Path] | None
) -> tuple[list[Path], frozenset[Path]]:
    """Resolve every output and its sidecar before spending, so a clash costs nothing."""
    out = req.out
    names = target_names(out.path, req.spec.variations)
    # Resolve first so the lock check and publication use the same absolute paths.
    targets = [root.resolve(name, out.fmt, overwrite=True) for name in names]
    replaceable = owned_paths
    if replaceable is None:
        replaceable = frozenset(targets) if out.overwrite else frozenset()
    for target in targets:
        sidecar = sidecar_path(target)
        if sidecar.is_dir():
            raise ValidationError(f"Sidecar path is a directory: {sidecar}")
        if target in replaceable:
            continue
        for path in (target, sidecar):
            if os.path.lexists(path):
                if owned_paths is not None:
                    raise FileExists(
                        f"{path} already exists and was not made by this build",
                        hint="Choose another output path",
                    )
                raise FileExists(f"Output already exists: {path}", hint="Set overwrite / --force")
    return targets, replaceable


@dataclass(frozen=True)
class _PaidCall:
    """What to write down about one paid request, however it ends."""

    ledger: UsageLedger
    provider: str
    model: str
    estimate: CostEstimate
    req: AudioRequest
    image_hashes: list[str]
    ctx: RunContext

    def returned(self, raws: Sequence[RawAudio], warnings: list[str]) -> list[dict[str, str]]:
        """Keep the audio and record the call.

        For each raw, where its bytes were saved: `original` is the audio as returned and
        `source` is what that audio was taken from (a video, or the clip a stinger was cut
        from), which was paid for too.
        """
        kept: list[dict[str, str]] = []
        for raw in raws:
            saved: dict[str, str] = {}
            if raw.data:
                try:
                    saved["original"] = str(self.ledger.keep_audio(raw.data, raw.fmt))
                except OSError as exc:
                    warnings.append(f"the original audio was not kept: {exc}")
            if raw.source:
                try:
                    saved["source"] = str(self.ledger.keep_audio(*raw.source))
                except OSError as exc:
                    warnings.append(f"the source file was not kept: {exc}")
            kept.append(saved)
        details: dict[str, Any] = {"audio": [s["original"] for s in kept if "original" in s]}
        sources = [s["source"] for s in kept if "source" in s]
        if sources:
            details["sources"] = sources
        outcome = "ok" if any(raw.data for raw in raws) else "no_audio"
        if problem := self._write(outcome, self.estimate, details):
            warnings.append(problem)
        return kept

    def failed(self, exc: BaseException) -> None:
        """Record a call that raised. Refusals that cannot have been billed cost 0."""
        if isinstance(exc, AudioBuildError) and exc.exit_code in (2, 3):
            return  # refused for the request or the account: nothing was made or charged
        may_bill = exc.may_bill if isinstance(exc, AudioBuildError) else True
        cost = (
            CostEstimate(usd=None, credits=None, basis="unknown")
            if may_bill
            else CostEstimate(usd=0.0, credits=None, basis="free")
        )
        message = self.ctx.secrets.redact(f"{type(exc).__name__}: {exc}")
        details = {"error": message, "estimated_usd": self.estimate.usd}
        if problem := self._write("error", cost, details):
            self.ctx.log.warning(problem)  # never hide the original error

    def _write(self, outcome: str, cost: CostEstimate, details: dict[str, Any]) -> str | None:
        redact = self.ctx.secrets.redact
        if outcome != "ok":
            # No file will carry this request's settings, so write them all down.
            spec = {f.name: getattr(self.req.spec, f.name) for f in fields(self.req.spec)}
            spec["images"] = self.image_hashes
            text = redact(json.dumps(spec, default=_plain))
            details = {**details, "request": json.loads(text)}
        try:
            prompt = redact(self.req.spec.prompt)
            self.ledger.record(
                self.provider,
                self.model,
                cost,
                prompt=prompt,
                outcome=outcome,
                details=details,
            )
            if outcome != "ok":
                entry = {"provider": self.provider, "model": self.model, "prompt": prompt}
                self.ledger.archive(
                    {**entry, "outcome": outcome, "cost": cost.to_json(), **details}
                )
        except OSError as exc:
            return f"usage was not recorded: {exc}"
        return None


def _plain(value: Any) -> Any:
    """For JSON: the request's read-only mappings become dicts, anything else text."""
    return dict(value) if isinstance(value, Mapping) else str(value)


def _call(
    provider: Provider,
    req: AudioRequest,
    ctx: RunContext,
    budget: BudgetProtocol,
    call: _PaidCall | None,
) -> Sequence[RawAudio]:
    policy = ctx.retry
    attempt = 1
    while True:
        try:
            return provider.generate(req, ctx)
        except BaseException as exc:
            if call is not None:
                call.failed(exc)
            retry = isinstance(exc, ProviderError) and exc.retryable
            if not retry or attempt >= policy.max_attempts:
                raise
        ctx.sleep(policy.base_delay_s * policy.backoff_factor ** (attempt - 1))
        budget.check_and_reserve(_RETRY_COST, calls=req.spec.variations)
        attempt += 1


def _unused(raws: Sequence[RawAudio], kept: Sequence[Mapping[str, str]]) -> list[str]:
    """What to say about each reply that had no usable audio, and where it was kept."""
    lines = []
    for raw, saved in zip(raws, kept, strict=True):
        if raw.data:
            continue
        parts = [str(raw.provider_meta["note"])] if raw.provider_meta.get("note") else []
        parts += [f"filtered: {reason}" for reason in raw.filtered]
        if "source" in saved:
            parts.append(f"kept as {saved['source']}")
        if parts:
            lines.append("; ".join(parts))
    return lines


def _per_file(estimate: CostEstimate, files: int) -> CostEstimate:
    return CostEstimate(
        usd=None if estimate.usd is None else estimate.usd / files,
        credits=None if estimate.credits is None else estimate.credits / files,
        basis=estimate.basis,
    )


def _redacted(provenance: Provenance, secrets: SecretSource) -> Provenance:
    return replace(
        provenance,
        prompt=None if provenance.prompt is None else secrets.redact(provenance.prompt),
        lyrics=None if provenance.lyrics is None else secrets.redact(provenance.lyrics),
    )


def archived(
    result: AudioResult,
    ledger: UsageLedger,
    *,
    original: str | None = None,
    source: str | None = None,
) -> AudioResult:
    """Add the file's record to the history. A failure warns; the file is already saved.

    `original` and `source` are the kept copies of a paid file's audio as returned and of
    what that audio was taken from.
    """
    try:
        extra = {key: path for key, path in (("original", original), ("source", source)) if path}
        ledger.archive({**result.to_json(), **extra})
    except OSError as exc:
        return replace(result, warnings=(*result.warnings, f"history was not recorded: {exc}"))
    return result


def save(result: AudioResult, data: bytes, *, overwrite: bool) -> None:
    """Both files or neither: no audio without provenance (G8)."""
    atomic_write(result.path, data, overwrite=overwrite)
    try:
        sidecar = json.dumps(result.to_json(), sort_keys=True, indent=2) + "\n"
        atomic_write(result.sidecar, sidecar.encode(), overwrite=overwrite)
    except BaseException:
        result.path.unlink(missing_ok=True)
        raise
