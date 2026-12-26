# Manifest builds

Describe a project's sounds in `audio.toml`, preview the cost, then build only what changed.

```toml
schema = 1                     # required
output_root = "assets/audio"   # inside the manifest's folder; default "."
max_cost_usd = 2.00            # optional cap for one build

[defaults]                     # apply to every asset
fmt = "ogg"
loudness_lufs = -16

[defaults.sfx]                 # apply to one kind
trim_silence = true

[[asset]]                      # 1 to 500 of these
id = "ui_click"                # a-z, 0-9, _ (up to 64)
kind = "sfx"
prompt = "click"
out = "ui/click"               # default "<kind>/<id>"
```

```bash
audio-build plan audio.toml                   # free
audio-build build audio.toml                  # build what is out of date
audio-build build audio.toml --only ui_click  # repeatable
audio-build build audio.toml --force          # rebuild selected assets, paying again
```

## Keys

`id`, `kind`, `prompt`, `out` belong to an asset. These can be on an asset or in `[defaults]`:
`provider`, `model`, `max_cost_usd`, `duration_s`, `variations`, `lyrics`, `voice`, `script`,
`instrumental`, `bpm`, `key`, `loopable`, `seed`, `images`, `provider_opts`, `fmt`,
`loudness_lufs`, `peak_dbtp`, `trim_silence`, `sample_rate`, `channels`.

An unknown key is an error, so typos do not pass silently.

Give each asset a distinct output path after format and variation suffixes are applied.
For portability to macOS, all platforms reject names that differ only in case or Unicode
normalization. For example, two variations of `cue.wav` reserve `cue_1.wav` and `cue_2.wav`,
so another asset cannot use `Cue_2.wav`.

## What gets built

```mermaid
flowchart TD
    M["audio.toml"] --> P["plan each asset (free)"]
    P --> Q{"locked hash and files match?"}
    Q -- yes --> S["skip"]
    Q -- no --> C{"total within max_cost_usd?"}
    C -- no --> X["refuse the whole build"]
    C -- yes --> G["generate, up to --jobs at once"]
    G --> K["update audio.lock.json per asset"]
```

`plan` gives each asset `build`, `skip` or `blocked` (no usable provider or a bad request). The
reason for a build is `new`, `changed`, `output names changed`, `output missing` or `forced`.
The hash covers the request, provider, model and reference image contents, not the output path.

- Even with `--force`, a build can replace only outputs listed for that asset in
  `audio.lock.json` and their matching sidecars. If a new output or its sidecar already
  exists, choose a different path. Keep damaged locks and restore from a backup.
- One failed asset does not stop the others; the exit code is 5 if any failed.
- `--jobs` is 1 to 8 (default 2).
- After Ctrl-C, finished assets stay locked and the rest build next time.

A complete example is in
[projects/last-light](https://github.com/bilGameForge/audio-build-subsys/tree/main/projects/last-light).
