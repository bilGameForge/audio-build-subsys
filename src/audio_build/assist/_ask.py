"""One structured question to a Gemini text model: JSON out, checked, retried once."""

from __future__ import annotations

import base64
import hashlib
import json
from collections.abc import Callable
from typing import Any

from audio_build.core.usage import UsageLedger
from audio_build.errors import AudioBuildError, ProviderError
from audio_build.models import CostEstimate
from audio_build.providers._gemini import KEY, make_client, map_error
from audio_build.providers.base import RunContext

MODEL = "gemini-3.8-flash"
PROVIDER = "assist"
# USD per 1M tokens for MODEL, read 2026-12-14. The list price ($0.75 in, $3.75 out) doubles
# on 2027-01-01 and the doubled figures are used: too high is safe. Audio input is assumed to
# cost the same as text (no separate rate was listed). Any other model is recorded as unknown.
PRICE_IN, PRICE_OUT = 1.50, 7.50
UNKNOWN = CostEstimate(usd=None, credits=None, basis="unknown")
_FREE = CostEstimate(usd=0.0, credits=None, basis="free")  # counts the call only


def _text(input: Any) -> str:
    """The words of a question, without any attached audio."""
    if isinstance(input, str):
        return input
    return "\n".join(part["text"] for part in input if part.get("type") == "text")


def _cost(model: str, usage: Any) -> CostEstimate:
    """From the token counts in the reply; unknown, never zero, when they are missing."""
    tokens_in = getattr(usage, "total_input_tokens", None)
    tokens_out = getattr(usage, "total_output_tokens", None)
    if model != MODEL or not isinstance(tokens_in, int) or not isinstance(tokens_out, int):
        return UNKNOWN
    thought = getattr(usage, "total_thought_tokens", None) or 0
    usd = (tokens_in * PRICE_IN + (tokens_out + thought) * PRICE_OUT) / 1e6
    return CostEstimate(usd=usd, credits=None, basis="per_token")


def _record(
    ledger: UsageLedger,
    ctx: RunContext,
    model: str,
    input: Any,
    cost: CostEstimate,
    outcome: str,
    details: dict[str, Any],
) -> None:
    """Write one call to the usage ledger and, with its answer or error, to the history."""
    prompt = ctx.secrets.redact(_text(input))
    if audio := _audio_hashes(input):
        details = {**details, "audio_sha256": audio}
    try:
        ledger.record(PROVIDER, model, cost, prompt=prompt, outcome=outcome, details=details)
        entry = {"provider": PROVIDER, "model": model, "prompt": prompt, "outcome": outcome}
        ledger.archive({**entry, "cost": cost.to_json(), **details})
    except OSError as exc:  # the call is already paid for: keep its answer
        ctx.log.warning("usage was not recorded: %s", exc)


def _audio_hashes(input: Any) -> list[str]:
    """Which audio a question was about, without storing it again."""
    if isinstance(input, str):
        return []
    parts = [p for turn in input for p in turn.get("content", [turn])]
    return [
        hashlib.sha256(base64.b64decode(p["data"])).hexdigest()
        for p in parts
        if p.get("type") == "audio"
    ]


def ask_json(
    ctx: RunContext,
    *,
    input: Any,
    schema: dict[str, Any],
    check: Callable[[Any], Any],
    model: str = MODEL,
    ledger: UsageLedger | None = None,
    transport: Any = None,
) -> Any:
    """Return `check(parsed JSON)`; a malformed answer is asked for once more, then fails."""
    key = ctx.secrets.get(KEY, provider=PROVIDER).reveal()
    client = make_client(key, transport)
    ledger = ledger or UsageLedger()
    problem = ""
    for _ in range(2):
        if ctx.budget is not None:
            ctx.budget.check_and_reserve(_FREE)
        try:
            response: Any = client.interactions.create(
                model=model,
                input=input,
                store=False,
                timeout=ctx.http_timeout_s,
                response_format={"type": "text", "mime_type": "application/json", "schema": schema},
            )
        except BaseException as exc:  # the SDK boundary
            error = map_error(exc, ctx, provider=PROVIDER) if isinstance(exc, Exception) else None
            may_bill = not isinstance(error, AudioBuildError) or error.may_bill
            if error is None or error.exit_code not in (2, 3):
                cost = UNKNOWN if may_bill else _FREE
                message = ctx.secrets.redact(str(error or type(exc).__name__))
                _record(ledger, ctx, model, input, cost, "error", {"error": message})
            if error is None:
                raise
            raise error from None
        answer = ctx.secrets.redact(response.output_text or "")
        cost = _cost(model, response.usage)
        _record(ledger, ctx, model, input, cost, "ok", {"response": answer})
        try:
            return check(json.loads(response.output_text or ""))
        except (ValueError, TypeError, KeyError) as exc:
            problem = str(exc)[:200]
    raise ProviderError(
        f"The assist model returned unusable JSON twice: {ctx.secrets.redact(problem)}",
        provider=PROVIDER,
    )
