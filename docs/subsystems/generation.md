# Generation and routing

## Kinds

`song`, `music`, `stinger`, `ambience`, `sfx`, `speech`. (`live` is reserved and has no provider.)

## Routing

Without `--provider`, the router walks your `[routing]` list for the kind, then the defaults, and
takes the first provider that is enabled, healthy and able to do everything asked (images, lyrics,
seed). Skipped providers and why are listed in the result's warnings.

| Kind | Default |
|---|---|
| song, music, stinger, ambience | `lyria` |
| speech | `gemini-tts` |
| sfx | `procedural` |

With `--provider`, that provider is used or the request fails.

## Request limits

| Field | Limit |
|---|---|
| prompt | 1 to 4000 characters |
| duration | 0.1 to 600 s (providers narrow this) |
| variations | 1 to 4, each billed |
| images | up to 10; PNG, JPEG or WebP, 7 MiB each |
| bpm | 40 to 240 |
| seed | 0 to 2147483647 |

`lyrics` needs kind `song`; `voice` and `script` need kind `speech`.

## Post-processing

Applied in this order when asked for: resample and remix, trim silence, loop, normalize loudness,
encode.

- Loudness is one static gain toward the target that never passes the true-peak ceiling
  (`--peak-dbtp`, default -1), so a peaky clip can land below the target. A warning says so.
- `--loop` crossfades the tail into the head; with `--bpm` the length is a whole number of beats.
- `ffmpeg` is needed for anything except unresampled WAV.

`audio-build process` applies the same chain to an existing file and keeps its recorded origin.
