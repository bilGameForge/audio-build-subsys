# Security

| Concern | What audio-build does |
|---|---|
| API keys | Read from the environment or a `0600` credentials file; refused if others can read it |
| Leaks | Loaded key values are redacted from errors, records and sidecars |
| Writing files | Outputs must be relative paths inside the output root; symlink escapes are refused |
| Overwriting | Refused unless `--force` / `overwrite` |
| Partial files | Written atomically |
| MCP inputs | Files, images and manifests must be inside the output root |
| MCP spending | `run_audio_build` only plans until `confirm=true`; the process has a call limit |
| Dependencies | Provider SDKs load only when used |

`generate_audio` over MCP spends money without a confirmation step: cap it with `max_cost_usd`,
`AUDIO_BUILD_MAX_CALLS` and your host's tool permissions.

Never put a key in an IDE's JSON config. Tests for these rules are in `tests/security/`.
