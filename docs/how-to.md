# How-to

Run these from a clone, after [the quickstart](quickstart.md). Prefix with `uv run` if the command
is not on your `PATH`.

## Make a free sound effect

```bash
audio-build sfx blip --out blip.wav
audio-build sfx "a zap" --provider-opt preset=laser --variations 3 --out laser.wav
```

Presets: `blip`, `click`, `coin`, `explosion`, `hit`, `jump`, `laser`, `powerup`.

## Make music or a jingle (paid)

```bash
audio-build music "Calm forest morning, gentle strings" --instrumental --max-cost 0.25 --out forest.wav
audio-build stinger "Bright level-complete jingle" --duration 4 --out win.wav
```

## Make speech (paid)

The prompt is the delivery style and `--script` is what is said.

```bash
audio-build speech "Warm and calm" --script "Welcome back." --voice Kore --out welcome.wav
```

For two speakers, name exactly two and start every line with a name:

```bash
audio-build speech "A tense radio call" \
  --script $'Keeper: Can you hear me?\nCaptain: Barely.' \
  --provider-opt 'speakers={"Keeper":"Kore","Captain":"Puck"}' --out call.wav
```

## Ask for realistic foley (paid)

```bash
audio-build sfx "a heavy iron door creaking open" --provider omni-sfx --duration 3 --out door.wav
```

## Draft and review (paid, small)

```bash
audio-build draft "boss fight music"
audio-build review forest.wav "calm forest morning"
```

## Fix up an existing file

```bash
audio-build process forest.wav --trim --lufs -16 --fmt ogg --out forest.ogg
audio-build probe forest.ogg
```

## Build a whole project

See [manifest builds](subsystems/manifest-builds.md).

## Check spend and setup

```bash
audio-build usage
audio-build doctor
```

## Set up Vertex AI

Follow the [setup checklist](setup-checklist.md), then run `scripts/setup-vertex.sh PROJECT_ID`.
