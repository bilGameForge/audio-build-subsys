# Developer guide

## Set up

```bash
git clone https://github.com/bilGameForge/audio-build-subsys && cd audio-build-subsys
uv sync --python 3.13 --group dev --extra lyria --extra vertex
./scripts/verify.sh
```

Read [AGENTS.md](https://github.com/bilGameForge/audio-build-subsys/blob/main/AGENTS.md) first. Its
record-keeping rules are binding: every path that writes audio calls `archived()`, and every paid
call calls `UsageLedger.record()` and `keep_audio()`.

## Layout

| Path | Holds |
|---|---|
| `src/audio_build/` | The package ([architecture](architecture.md)) |
| `tests/` | [Test tiers](TESTING.md) |
| `schemas/` | JSON output contracts |
| `specs/001-audio-build/` | Original plan and research |
| `site-src/` | Builds this site |

## Add a provider

1. Write `providers/<name>.py` with a class that satisfies `Provider` in `providers/base.py`:
   `id`, `capabilities`, `validate`, `estimate`, `generate`, `health`, `live`.
2. Import any SDK lazily. Turn off SDK retries so a call is not billed twice.
3. `estimate` returns `usd=None` when the price is unknown, not 0.
4. Map HTTP failures with `error_for_status`. If paid bytes are converted before returning, put
   the original in `RawAudio.source`.
5. Register it in `BUILTINS` in `providers/registry.py`, add it to both provider maps in
   `config.py`, and add its extra to `pyproject.toml`.
6. Add it to `tests/contract/test_provider_contract.py`, write unit tests with no network, and a
   live test that writes to the permanent archive.
7. Document it in [providers](providers.md) and add it to `site-src/gen_index.py`.

Outside this repository, a package can register one through the `audio_build.providers` entry
point group. Its id must not clash with a built-in.

## Before you commit

- `./scripts/verify.sh` passes.
- Docs match behavior. After editing the site: `python3 site-src/gen_index.py` and
  `python3 site-src/gen_art.py`.
- No keys, ledgers, archives or machine names; the repository is public.
