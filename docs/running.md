# Running audio-build

For first-time setup see the [quickstart](quickstart.md).

## Requirements

- [uv](https://docs.astral.sh/uv/); Python 3.10+, or 3.11+ for the Google providers
- `ffmpeg` for MP3, OGG, FLAC, resampling and `omni-sfx`
- Extras: `lyria` (Lyria, speech), `sfx` (`omni-sfx`), `vertex` (`lyria-vertex`), `all`

## Three ways to run it

| Surface | Command | Guide |
|---|---|---|
| CLI | `uv run audio-build --help` | [How-to](how-to.md) |
| MCP server | `uv run audio-build-mcp` | [MCP server](subsystems/mcp-server.md) |
| Python | `from audio_build import api` | [Python API](subsystems/python-api.md) |

Every command takes `--json` for machine output and `--root` for the output folder.

## Settings

| Setting | Where |
|---|---|
| `GEMINI_API_KEY` | environment, or `~/.config/audio-build/credentials.toml` (mode 0600) |
| Routing, allowance, providers, `max_calls` | `~/.config/audio-build/config.toml` |
| `AUDIO_BUILD_MAX_CALLS` | environment; overrides `max_calls` |
| `AUDIO_BUILD_OUTPUT_ROOT` | environment; MCP server only |
| `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` | environment; `lyria-vertex` |

```toml
max_calls = 50            # top-level keys go before the tables

[routing]
sfx = ["procedural"]

[allowances]
api_credits_usd = 100.0

[providers.omni-sfx]
enabled = false
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Unexpected error |
| 2 | Bad request, unsupported, path or manifest problem |
| 3 | Missing credential or billing problem |
| 4 | Content filtered |
| 5 | Provider, post-processing or build failure |
| 7 | Budget exceeded |
| 130 | Interrupted |

## Troubleshooting

Start with `audio-build doctor`: it makes no network or paid calls.

| Symptom | Fix |
|---|---|
| `insecure_credentials_file` | `chmod 600 ~/.config/audio-build/credentials.toml` |
| `ffmpeg_missing` | Install ffmpeg, or ask for WAV |
| `billing_error` | Fix billing in AI Studio or Cloud; the key is fine |
| `content_filtered` | Reword the prompt |
| `file_exists` | Choose another `--out`, or pass `--force` |
| `budget_exceeded` | Raise the cap or `AUDIO_BUILD_MAX_CALLS` |
