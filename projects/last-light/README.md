# Last Light (trial project)

An invented point-and-click puzzle game, used to try audio-build on something realistic:
a keeper must relight a lighthouse before a storm brings a boat onto the rocks.

| File | What it makes | Cost |
|---|---|---|
| `audio.toml` | music, ambience, a stinger, two voice lines, game and foley effects | about $0.85 |
| `vertex.toml` | one instrumental cue through Vertex AI (needs setup) | about $0.06 |

```bash
cd projects/last-light
audio-build plan audio.toml      # free: shows what would be built and the estimate
audio-build build audio.toml --only ui_click --only item_found --only lamp_powerup   # free
audio-build build audio.toml     # paid: everything else
```

Output goes to `assets/`, which Git ignores. Keep it: each file has a `.audio.json` sidecar.
