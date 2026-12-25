# MCP server

`audio-build-mcp` speaks MCP over stdio.

```bash
claude mcp add audio-build -s user -- uv run --directory /path/to/audio-build-subsys audio-build-mcp
```

Configs for other hosts are in
[examples/mcp](https://github.com/bilGameForge/audio-build-subsys/tree/main/examples/mcp).

Set `AUDIO_BUILD_OUTPUT_ROOT` to the folder the server may read and write. Without it, that is the
folder the server starts in.

| Tool | Costs money | Notes |
|---|---|---|
| `list_audio_providers` | no | Call first |
| `generate_audio` | online providers | |
| `process_audio` | no | |
| `plan_audio_build` | no | |
| `run_audio_build` | yes, with `confirm=true` | Without it, returns the plan |
| `draft_music_prompt` | yes, small | |
| `review_audio` | yes, small | |
| `probe_audio` | no | |
| `audio_usage` | no | |

Every reply is JSON; a failure has `code`, `message`, `hint` and `provider`. A tool gives up after
300 s, but the provider may still finish and bill the call.
