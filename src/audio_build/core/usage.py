"""Append-only ledger of paid calls, its monthly rollup (UTC months), and the build history.

`usage.jsonl` has one line per paid call, failed ones included. `history.jsonl`, beside it,
has one line per file written (the whole sidecar record, so it survives when the file is
deleted or overwritten) and one per paid call that built nothing, with the request. `audio/`,
also beside it, holds the audio of every paid call as the provider returned it.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from audio_build.models import CostEstimate

DEFAULT_USAGE_PATH = Path("~/.local/share/audio-build/usage.jsonl")
WARN_FRACTION = 0.8


@dataclass(frozen=True)
class UsageSummary:
    month: str  # YYYY-MM
    calls: int
    usd: float  # known costs only
    credits: float
    unknown_cost_calls: int
    allowance_usd: float
    fraction: float | None  # of the allowance; None when the allowance is 0
    warnings: tuple[str, ...] = ()


class UsageLedger:
    def __init__(
        self, path: Path = DEFAULT_USAGE_PATH, *, clock: Callable[[], float] = time.time
    ) -> None:
        self.path = path.expanduser()
        self._clock = clock

    @property
    def history_path(self) -> Path:
        return self.path.with_name("history.jsonl")

    def record(
        self,
        provider: str,
        model: str,
        cost: CostEstimate,
        *,
        prompt: str | None = None,
        outcome: str = "ok",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Record one paid call. The caller redacts `prompt` and `details`."""
        entry: dict[str, Any] = {"ts": self._now().isoformat()}
        entry |= {"provider": provider, "model": model, "prompt": prompt, "outcome": outcome}
        entry |= cost.to_json()
        _append(self.path, {**entry, **(details or {})})

    def keep_audio(self, data: bytes, fmt: str) -> Path:
        """Save paid audio as returned, named by its hash, so no later step can lose it."""
        suffix = fmt if re.fullmatch(r"[a-z0-9]{1,8}", fmt) else "bin"
        path = self.path.with_name("audio") / f"{hashlib.sha256(data).hexdigest()}.{suffix}"
        if path.exists():
            return path
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=path.parent, suffix=".part")  # mode 0600
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
            os.replace(temp, path)
        finally:
            Path(temp).unlink(missing_ok=True)
        return path

    def archive(self, record: dict[str, Any]) -> None:
        """Add one line to the history: a written file, or a call that built nothing."""
        _append(self.history_path, {"ts": self._now().isoformat(), **record})

    def month_summary(self, *, allowance_usd: float, month: str | None = None) -> UsageSummary:
        month = month or self._now().strftime("%Y-%m")
        calls = unknown = damaged = 0
        usd = credits = 0.0
        if self.path.exists():
            with self.path.open("rb") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    try:
                        ts, line_usd, line_credits = _parse(line)
                    except (ValueError, KeyError, TypeError):
                        damaged += 1
                        continue
                    if not ts.startswith(month):
                        continue
                    calls += 1
                    unknown += line_usd is None
                    usd += line_usd or 0.0
                    credits += line_credits or 0.0

        fraction = usd / allowance_usd if allowance_usd else None
        warnings = []
        if fraction is not None and fraction >= WARN_FRACTION:
            warnings.append(f"{fraction:.0%} of the ${allowance_usd:.2f} monthly allowance used")
        if unknown:
            warnings.append(f"{unknown} call(s) of unknown cost are not in the total")
        if damaged:
            warnings.append(f"{damaged} unreadable ledger line(s) skipped in {self.path}")
        return UsageSummary(
            month, calls, usd, credits, unknown, allowance_usd, fraction, tuple(warnings)
        )

    def _now(self) -> datetime:
        return datetime.fromtimestamp(self._clock(), tz=timezone.utc)


def _append(path: Path, entry: dict[str, Any]) -> None:
    """Append one line with a single O_APPEND write, so writers do not interleave."""
    line = json.dumps(entry, sort_keys=True).encode() + b"\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        size = os.fstat(fd).st_size
        if size and os.pread(fd, 1, size - 1) != b"\n":  # earlier write was cut off
            line = b"\n" + line
        os.write(fd, line)
    finally:
        os.close(fd)


def _parse(line: bytes) -> tuple[str, float | None, float | None]:
    data = json.loads(line)
    ts = data["ts"]
    amounts = (data["usd"], data["credits"])
    if not isinstance(ts, str) or any(
        a is not None and not (isinstance(a, (int, float)) and math.isfinite(a) and a >= 0)
        for a in amounts
    ):
        raise ValueError("bad ledger entry")
    return ts, amounts[0], amounts[1]
