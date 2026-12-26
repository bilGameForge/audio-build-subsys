# Testing

```bash
./scripts/verify.sh                     # ruff, mypy, and offline tests
./scripts/verify.sh --tier smoke        # offline CLI plan with spaces and Unicode in the path
./scripts/verify.sh --tier perf         # provider estimate counts for 500 assets
./scripts/verify.sh --tier security     # one tier
AUDIO_BUILD_LIVE=1 ./scripts/verify.sh --tier live   # spends money
```

Offline tests use recorded responses and need no key. Live tests make real, billed calls and keep
their output in a permanent folder (default `~/audio-build-samples/`).

## Not verified

- The `lyria-vertex` live test has not run: it needs a Google Cloud project.
- The `omni-sfx` live test has not run on its own; the provider was exercised by a trial build.
- MCP configs have not been run inside Cursor.

## This site

The Markdown viewer is built from `site-src/`: `npm ci && npm run build`.
The art is made by `python3 site-src/gen_art.py`.
