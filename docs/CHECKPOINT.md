---
status: BLOCKED on owner — Google billing
next: after the owner fixes billing, `AUDIO_BUILD_LIVE=1 ./scripts/verify.sh --tier live` (paid, ~$0.20; ask first)
---

# Checkpoint — audio-build — 2026-12-14

**Status:** all v1 tasks built (plan: `specs/001-audio-build/plan.md`; Tasks 8 and 12 dropped by the owner). What is left is checking against the real services.

- **Repo:** https://github.com/bsommers/audio-build-subsys (public), branch `main`, in sync with `origin` at `4bdfd42` before this checkpoint.
- **Baseline (2026-12-14):** `./scripts/verify.sh` → ruff and mypy clean, **404 passed, 7 skipped, 7 deselected**.
- **Toolchain:** Python 3.13 via `uv`; `uv sync --python 3.13 --group dev --extra lyria`; `ffmpeg`, `gcloud` on PATH.

## Open
- **Live tests are blocked:** 2026-12-14, LV1–LV3, LV6, LV8 all got HTTP 403 "billing account has a payment or verification issue" (raised as `BillingError`). Owner to fix at aistudio.google.com/billing and check that the key's project is linked to that billing account.
- **LV5 (`lyria-vertex`) skipped:** no ADC or project. Unverified: Vertex request/response shape, the $0.06/clip price (not in `research.md`), the private SDK `_api_client` call. Only `lyria-002` (instrumental; music and ambience).
- **MCP config paths UNVERIFIED:** Antigravity, Grok Build, and Cursor project-level (`examples/mcp/`).
- **MCP host test passed (2026-12-14):** headless Claude Code 2.1.347, stdio, no credentials; all 9 tools listed and called. Online providers and the `claude mcp add` install command not exercised.
- **Found in that test, not fixed:** `examples/game-sfx.toml` sounds skip loudness normalization (under 400 ms); `list_audio_providers` shows the test-only `fake` provider as usable.
- **Not tried:** nobody has listened to the procedural presets.
- **Owner to decide:** whether to add an Omni `sfx` provider after listening to the test effects.
- **Vertex spike and real credit amount/expiry** (Task 1 leftovers).

## Owner decisions
- Standing: commit and push straight to `main`, no PRs.
- 2026-12-10: Lyria RealTime (`lyria-live`, Task 8) and Flow Music (Task 12) dropped from v1.
- Paid calls need a go-ahead each session. About $1.30 spent so far (list-price estimate).

## State
- API key is in `~/.config/audio-build/credentials.toml`; never print it.
- No background jobs or processes from this project.

## Gotchas and dead ends
- Gemini audio models exist only on API `v1beta`; the SDK default `v1` returns 404.
- SDK default retries can double-bill: providers set `attempts: 1`.
- The `recitation` filter blocks some ordinary prompts; both filter codes map to `ContentFiltered`.
- `google-genai` 3.9 needs Python 3.11+ (marker on the extra); the package stays 3.10+.
- `cvm` (Docker backend) exited 0 with no output or changes on 2026-12-13, even for a trivial task; it had worked for Task 15. Suspected expired agent login, unconfirmed.

## History
Per-task detail is in `git log` and earlier versions of this file.
