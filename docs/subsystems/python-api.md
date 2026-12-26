# Python API

```python
from audio_build import api

session = api.Session.create("out")   # output root
[result] = api.generate(session, kind="sfx", prompt="blip", out="click.wav")
print(result.path, result.duration_s, result.provenance.provider)
```

| Function | Returns |
|---|---|
| `api.generate(session, kind=..., prompt=..., ...)` | list of `AudioResult` |
| `api.plan(session, manifest)` / `api.build(session, manifest)` | `BuildPlan` / `BuildReport` |
| `api.post_process(session, path, ...)` | `AudioResult` |
| `api.probe(path)` | `ProbeResult` |
| `api.draft(session, ask)` / `api.review(session, path, request)` | `Draft` / `Review` |
| `api.providers_json(session)`, `api.doctor(session)`, `api.usage(session)` | dict |

Failures raise subclasses of `audio_build.errors.AudioBuildError`, each with `code`, `hint` and
`exit_code`. JSON shapes are in
[schemas/](https://github.com/bilGameForge/audio-build-subsys/tree/main/schemas).
