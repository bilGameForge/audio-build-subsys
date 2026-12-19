# How-to

Run these from a clone, after [the quickstart](quickstart.md). Prefix with `uv run` if the command
is not on your `PATH`.

## Make a free sound effect

```bash
audio-build sfx blip --out click.wav
```

## Make music or speech (paid)

```bash
audio-build music "Calm forest morning, gentle strings" --duration 30 --max-cost 0.25 --out forest.wav
audio-build speech "Warm and calm" --script "Welcome back." --voice Kore --out welcome.wav
```

## Ask for realistic foley (paid)

```bash
audio-build sfx "a heavy iron door creaking open" --provider omni-sfx --duration 3 --out door.wav
```

## Fix up an existing file

```bash
audio-build process forest.wav --trim --lufs -16 --fmt ogg --out forest.ogg
```

## Build a whole project

```bash
audio-build plan projects/last-light/audio.toml    # free preview
audio-build build projects/last-light/audio.toml --only ui_click --root projects/last-light
```

## Check spend and setup

```bash
audio-build usage
audio-build doctor
```

## Set up Vertex AI

Follow the [setup checklist](setup-checklist.md), then run `scripts/setup-vertex.sh PROJECT_ID`.
