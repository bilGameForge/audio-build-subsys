---
status: v1 done; live tests pass except Vertex; full build record added (4016a43)
next: no work in progress; owner listens to the samples and picks an item under Open. Baseline: `./scripts/verify.sh`
---

# Checkpoint — audio-build — 2026-12-14

**Status:** all v1 tasks built (plan: `specs/001-audio-build/plan.md`; Tasks 8 and 12 dropped by the owner). What is left is checking against the real services.

- **Repo:** https://github.com/bsommers/audio-build-subsys (public), branch `main`, pushed to `origin`.
- **Baseline (2026-12-14):** `./scripts/verify.sh` → ruff and mypy clean, **409 passed, 7 skipped, 7 deselected**.
- **Toolchain:** Python 3.13 via `uv`; `uv sync --python 3.13 --group dev --extra lyria`; `ffmpeg`, `gcloud` on PATH.

## Open
- **Live tests pass (2026-12-14, after the owner fixed billing):** `AUDIO_BUILD_LIVE=1 ./scripts/verify.sh --tier live` → 5 passed, 1 skipped (LV1–LV3, LV6, LV8 passed).
- **LV5 (`lyria-vertex`) skipped:** no ADC or project. Unverified: Vertex request/response shape, the $0.06/clip price (not in `research.md`), the private SDK `_api_client` call. Only `lyria-002` (instrumental; music and ambience).
- **MCP config paths (checked 2026-12-14, docs):** all three now sourced. Grok global config: 9 tools listed by `grok mcp doctor`. Antigravity global: listed by `agy mcp list`, server not started. Not run in Cursor (`cursor-agent` here is a link to Grok's binary) or with a project config in any host.
- **MCP host test passed (2026-12-14):** headless Claude Code 2.1.347, stdio, no credentials; all 9 tools listed and called. Online providers and the `claude mcp add` install command not exercised.
- **Not tried:** nobody has listened to the procedural presets or the live samples (`~/audio-build-samples/2026-12-14-live/`; its records were lost, `RECONSTRUCTED.md` there).
- **Record gaps, not fixed:** a paid call returning no audio is only in `usage.jsonl`; a call that errors (timeout) is not recorded; history is local, not backed up, and holds no audio; assist cost is unknown.
- **Owner to decide:** whether to add an Omni `sfx` provider after listening to the test effects.
- **Vertex spike and real credit amount/expiry** (Task 1 leftovers).

## Owner decisions
- 2026-12-14: keep a full record of everything built (sidecars, prompts, model, cost). Rule in `AGENTS.md`. Verbatim: "make sure we save the .audio.json files, the prompts, model, cost data going forward. record this into the process in a durable way so that we have a full record of what is built going forward".
- Standing: commit and push straight to `main`, no PRs.
- 2026-12-10: Lyria RealTime (`lyria-live`, Task 8) and Flow Music (Task 12) dropped from v1.
- Paid calls need a go-ahead each session. About $1.50 spent so far (list-price estimate).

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
