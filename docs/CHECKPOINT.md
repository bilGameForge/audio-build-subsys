---
status: v0.1.0 released 2026-12-25; merged since and unreleased: lyria-vertex vocals and images (unverified live), manifest output protection (#9)
next: nothing queued; the owner picks
---

# Checkpoint — audio-build — 2026-12-26

- **Repo:** https://github.com/bilGameForge/audio-build-subsys (public), branch `main`.
- **Baseline:** `./scripts/verify.sh` → ruff and mypy clean, **488 passed, 7 skipped, 10 deselected**.
  Run on 2026-12-26 on Linux from a clean export of this checkpoint's branch, rebased onto `main` at
  `35186cb` (after pull requests #9 and #10). `--tier all` there: 491 passed, 7 skipped, 7 deselected.
  Before #9 it was 475 passed, 7 skipped, 8 deselected (`main` at `e18f733`).
- **Toolchain:** Python 3.13 via `uv`; `uv sync --python 3.13 --group dev --extra lyria --extra vertex`.

## Next
1. Nothing is queued. The run from game-pipeline's `audio_bank` and `tts_speech` stages was done offline
   on 2026-12-26 (see Open). A paid run from there has not been approved.
2. `lyria-vertex` on Lyria 3: to try it, `docs/setup-checklist.md`, then LV5 (about $0.04, needs a go-ahead).
3. "Imperial thought agents": set aside by the owner on 2026-12-20. The description is not in any transcript, memory or repo file; ask for it again if they raise it.

## Handbook and game-skills
- Handbook: the release change is pull request #10 in game-factory-handbook
  (https://github.com/bilGameForge/game-factory-handbook/pull/10), pushed on 2026-12-26 at the owner's
  request and merged as 3c2d89b6. It sets the catalog status to `released`, updates the page and index row,
  and re-renders the ecosystem map. `npm run verify` and `npm test` were green on it after a rebase onto
  the handbook's `main`. Nothing else is owed for the release.
- game-skills: nothing to update. The two audio skills are still planned, and the release changed no
  command, flag, format or paid behaviour.
- Pull request #7 (vocals, lyrics and images for `lyria-vertex`), checked 2026-12-26: it changed no purpose,
  entry point, status or integration, and the handbook page names the providers without describing them,
  so nothing is owed for it. game-skills still lists the two audio skills as proposals only.
- Pull requests #9 and #10 came from another session on 2026-12-26 (see Open). The handbook script that
  #10 names, `scripts/bootstrap.mjs`, arrived with the handbook's pull request #12, merged the same day.
  The handbook page, read on 2026-12-26, describes builds in one summary paragraph and says nothing about
  `--force` or overwriting, so #9 leaves it accurate. Not checked from here: the catalog entry, and
  whether that session recorded anything as owed.

## Open
- **v0.1.0 released (2026-12-25, owner's request):** annotated tag `v0.1.0` at `3ad1688`, published at
  https://github.com/bilGameForge/audio-build-subsys/releases/tag/v0.1.0, with `CHANGELOG.md` (PR #5).
  Checked first: the full verify, `uv build`, and the wheel in a clean environment (`--help`, `sfx blip`).
  No wheel or sdist is attached, nothing is on PyPI, and the live tier was not run.
  The repo has **no LICENSE file** and no `license` field in `pyproject.toml`; that is the owner's call.
- **`main` is protected (found 2026-12-25):** a direct push is refused, admins included. Changes go through
  a pull request; no approval is required, so the author can merge once conversations are resolved. This
  overrides the older standing decision below. Tags are not protected.
- **Merged from another session (2026-12-26):** pull requests #9 (`fix/build-ownership`, 20:41 UTC) and
  #10 (`docs/game-bootstrap`, 20:49 UTC) went into `main` while this checkpoint was still unpushed.
  #9, by its description and `docs/subsystems/manifest-builds.md`: even with `--force`, a build replaces
  only the outputs that `audio.lock.json` lists for that asset and their sidecars; a malformed file list in
  the lock is rejected and the lock is kept; planned paths are normalised and a trailing dot component is
  refused; the smoke and perf tiers now have tests (they collected none before). It changed `core/build.py`,
  `core/generate.py` and `core/paths.py`.
  #10: a "Game toolchain" block in `README.md` and `AGENTS.md` that points at the handbook's bootstrap
  script, beside the older "Bootstrap first" block.
  Checked from here: the baseline above, `--tier smoke` (1 passed) and `--tier perf` (2 passed).
  Not reviewed from here: the code of #9. `CHANGELOG.md` has no entry for #9 under "Unreleased".
- **Merged branches deleted (2026-12-26, owner's request):** the nine remote branches whose pull requests
  are merged (#1, #2, #3, #4, #7, #8, #9, #10, #11) were deleted from GitHub, so `main` was the only branch
  left. Checked first: each branch tip was the head of its merged pull request, and none held anything
  `main` lacks. GitHub keeps each under its pull request (`refs/pull/<n>/head`), so any can be restored.
  An earlier try that day was refused because the active login could only read (see Gotchas).
- **Run from game-pipeline, offline (2026-12-26):** game-pipeline's `main` (`718f206`) drove this repo's
  `main` (`e18f733`) with free providers only. Its own system test for the offline sound bank passed. An
  offline run made `procedural` effects for real and put silent placeholders where a paid provider was
  named. A run in its `real` mode with this tool's `fake` provider made ambience, music, a stinger, a song,
  a looped effect and two speech lines with `--voice`: every flag it passes was accepted, and it read
  `provenance` and `duration_s` from the result. Cost $0. No paid provider was called, so Lyria and Gemini
  speech were not exercised from there.
  **Gap, for game-pipeline's session:** it deletes its work folder after each stage, so the `.audio.json`
  sidecar is lost and only the audio goes into its store. Its stage record keeps the prompts (in `params`),
  cost, provider, model, seed, duration, licence and watermark, and this tool's `history.jsonl` keeps a
  line per file, whose paths point into the deleted folder. That conflicts with the 2026-12-14 decision
  below. Not fixed from here: the handbook has each session edit only its own repo. Also seen: its default
  provider for an `sfx` asset is `procedural`, which makes only the eight preset effects and exits 2 on
  any other prompt.
- **Live tests pass (2026-12-14, after the owner fixed billing):** `AUDIO_BUILD_LIVE=1 ./scripts/verify.sh --tier live` → 5 passed, 1 skipped (LV1–LV3, LV6, LV8 passed).
- **LV5 (`lyria-vertex`) skipped:** no ADC or project. Unverified: that the service accepts the SDK's request,
  the reply format (MP3 documented, one note says WAV), the filtered-reply shape, the $0.04/$0.08 prices.
  Vocals, lyrics and images added 2026-12-25 (mocked only). Also unverified: the `user_input` request shape
  with an image, inline JPEG/WebP (the guide shows PNG), and that the first reply text block is the lyrics.
- **MCP config paths (checked 2026-12-14, docs):** all three now sourced. Grok global config: 9 tools listed by `grok mcp doctor`. Antigravity global: listed by `agy mcp list`, server not started. Not run in Cursor (`cursor-agent` here is a link to Grok's binary) or with a project config in any host.
- **MCP host test passed (2026-12-14):** headless Claude Code 2.1.347, stdio, no credentials; all 9 tools listed and called. Online providers and the `claude mcp add` install command not exercised.
- **Listening (2026-12-14):** owner says "they all sound good so far". All 8 presets were played (`~/audio-build-samples/2026-12-14-presets/`); how many of the live samples were heard is not confirmed (`~/audio-build-samples/2026-12-14-live/`; its records were lost, `RECONSTRUCTED.md` there).
- **Record gaps closed (2026-12-14):** failed, empty and assist calls are recorded; paid audio is kept in `audio/` beside the ledger; assist cost comes from token counts (doubled 2027 price). Not exercised with a real call. The data folder is backed up daily (below); `audio/` is never pruned.
- **Last two record gaps closed (2026-12-25, owner's request):** a stinger's whole clip is kept as its `source`
  (in `audio/`, named in the call's usage line and the file's history line, as the `omni-sfx` video already was).
  A reply in an unexpected format, or a clip that cannot be cut, is kept the same way instead of raising:
  `unusable()` in `providers/base.py`; the call is recorded `no_audio` at its estimated cost, the error says
  where the file is, and no further variation is requested. This changes that error from `provider_error` to
  `no_audio_returned` (exit code 5 either way). Tested with recorded replies only; no real call returned an
  odd format. Not covered: a reply whose base64 cannot be decoded.
- **`omni-sfx` added (2026-12-19, owner's request):** three real 3 s calls in the trial build, judged good by ear; LV9 live test is `tests/live/test_omni_sfx_live.py`.
- **Vertex spike and real credit amount/expiry** (Task 1 leftovers).

- **Trial build accepted (2026-12-19):** after playing `projects/last-light/assets/` (11 sounds, 8 paid, about $0.84) the
  owner said "they all sound good". Nothing to redo, including those flagged clipped at source (`theme`, `storm_bed`,
  `lamp_lit`) or below -16 LUFS (`iron_door`, `rain_window`, `keeper_intro`). Usage for 2026-12: $0.88, 9 paid calls
  (list-price estimate). No further paid call is approved.

- **Pages site (2026-12-19, owner's request):** `docs/index.html`, built by `site-src/` (`npm ci && npm run build`,
  `gen_index.py`, `gen_art.py`); `tests/unit/test_pages_site.py` keeps counts in step. GitHub Pages **enabled** 2026-12-19
  (owner: "yes, enable GitHub Pages"), from `main` `/docs`: https://bilgameforge.github.io/audio-build-subsys/ (the address changed when the repo moved; checked 2026-12-25) `npm audit`: 2 low (KaTeX).

- **Docs suite (2026-12-19):** user, system and developer docs under `docs/` (index `docs/README.md`), diagrams in
  `docs/diagrams/`. A new doc must be listed in `DOCS` in `site-src/gen_index.py` (a test checks).

- **Daily backup (2026-12-19, owner's request):** a systemd user timer on the owner's machine (`audio-build-backup.timer`,
  outside this repo) copies the data folder, `~/audio-build-samples/` and `projects/` to a second machine, deleting nothing.
  Verified by checksum (13, 22 and 27 files). A project outside this repo is not covered.
- **Vertex walkthrough given (2026-12-19):** owner has not run it. A third-party listing says `lyria-002` shuts down
  2027-01-28; no Google notice found. Check before spending time on Vertex.
  Rechecked 2026-12-24: two third-party listings give that date (announced 2026-12-14, replacement Lyria 3);
  Google's model, deprecation and release-note pages read show no notice.

## Owner decisions
- 2026-12-26: asked to carry on with the merges and to coordinate across branches and remotes. Nothing was
  left to merge then: #7 and #8 were already in `main`, and the handbook's #10 was merged.
- 2026-12-26 (evening): "continue", on a status whose only open item was to push this checkpoint, open
  its pull request and merge it. Taken as a go-ahead for that and nothing else. Merged as #11 (`e9e2302`).
- 2026-12-26 (evening): "yes, delete the nine merged branches". Done (see Open).
- 2026-12-25: "add vocals and image input to lyria-vertex". Merged on 2026-12-26 as pull request #7
  (`22527ab`), after the `v0.1.0` tag, so it is unreleased.
- 2026-12-25 (later): "move the lyria-vertex provider to Lyria 3". Replaces the parking below.
- 2026-12-25: Vertex parked ("fix the record-keeping gaps and park Vertex"). Reason given to the owner:
  `lyria-vertex` only offers `lyria-002`, reported to shut down 2027-01-28, and `lyria` already covers music.
- 2026-12-14: keep a full record of everything built (sidecars, prompts, model, cost). Rule in `AGENTS.md`. Verbatim: "make sure we save the .audio.json files, the prompts, model, cost data going forward. record this into the process in a durable way so that we have a full record of what is built going forward".
- Standing (until 2026-12-25): commit and push straight to `main`, no PRs. No longer possible: see the
  protection note under Open.
- 2026-12-10: Lyria RealTime (`lyria-live`, Task 8) and Flow Music (Task 12) dropped from v1.
- Paid calls need a go-ahead each session. About $1.50 spent up to 2026-12-14 (list-price estimate).

## State
- API key is in `~/.config/audio-build/credentials.toml`; never print it.
- No background jobs from this project apart from the daily backup timer.

## Gotchas and dead ends
- Gemini audio models exist only on API `v1beta`; the SDK default `v1` returns 404.
- SDK default retries can double-bill: providers set `attempts: 1`.
- The `recitation` filter blocks some ordinary prompts; both filter codes map to `ContentFiltered`.
- `google-genai` 3.9 needs Python 3.11+ (marker on the extra); the package stays 3.10+.
- Pushing needs the GitHub login that can write here. On 2026-12-26 the `gh` CLI on the owner's machine had
  another login active that can only read this repository, and `git push` was refused with 403. By that
  evening the login that can write was active again. `gh auth status` shows which login is active, and
  `gh api repos/bilGameForge/audio-build-subsys --jq .permissions` shows whether it can push.
- `main` can move under a session, because other sessions merge here too. Run `git fetch` before writing
  the baseline or the branch list into this file: on 2026-12-26 this checkpoint was written against
  `e18f733` after #9 and #10 had already been merged.
- `cvm` (Docker backend) exited 0 with no output or changes on 2026-12-13, even for a trivial task; it had worked for Task 15. Suspected expired agent login, unconfirmed.

## History
Per-task detail is in `git log` and earlier versions of this file.
