# Setup checklist

Everything needed to run audio-build against the real services, and its state on 2026-12-19.

## Keys, accounts and projects

| # | Item | Needed for | State |
|---|---|---|---|
| 1 | Google AI Studio API key (`GEMINI_API_KEY`, in `~/.config/audio-build/credentials.toml`, mode 0600) | `lyria`, `gemini-tts`, `omni-sfx`, assist | present |
| 2 | Billing on that AI Studio project (Ultra API credits claimed) | the same | worked on 2026-12-14; credit amount and expiry not recorded |
| 3 | A Google Cloud project (note its **project ID**) | `lyria-vertex` | **you create** |
| 4 | A billing account linked to that project | `lyria-vertex` | **you link** |
| 5 | `aiplatform.googleapis.com` (Vertex AI API) enabled on it | `lyria-vertex` | the script does it |
| 6 | Application Default Credentials (a login, not a key file) | `lyria-vertex` | **you log in** |
| 7 | IAM role `roles/aiplatform.user` on the project | `lyria-vertex` | project owners need nothing more |
| 8 | `gcloud` and `ffmpeg` on `PATH` | Vertex login, audio processing | present |
| 9 | Python extras `lyria` and `vertex` (`uv sync --extra lyria --extra vertex`) | SDK | installed |

Vertex needs **no API key** and no service-account key file for local use.

## Vertex steps

**Parked on 2026-12-25.** `lyria-vertex` only offers `lyria-002`, which two third-party
listings say shuts down on 2027-01-28 (Google has published no notice), and the `lyria`
provider already covers music. The steps below still apply if that changes.

1. Create a project at <https://console.cloud.google.com/projectcreate> and link billing at
   <https://console.cloud.google.com/billing>. To have any Cloud credits from your Google
   subscription apply, pick the billing account that holds them.
2. Log in (both commands open a browser):

   ```bash
   gcloud auth login
   gcloud auth application-default login
   ```
3. `scripts/setup-vertex.sh YOUR_PROJECT_ID` (enables the API, sets the quota project, adds
   the config section).
4. `uv run audio-build doctor` should list `lyria-vertex: ok`.
5. One paid test, about $0.06:
   `AUDIO_BUILD_LIVE=1 ./scripts/verify.sh --tier live --provider vertex`

## Not verified yet

- No real Vertex call has been made: the request shape, the $0.06 price and whether credits
  apply to the bill are unchecked. Check Cloud Billing after the first call.
- Google's model page listed `lyria-002` as generally available (searched 2026-12-19). One
  third-party listing gives a shutdown date of 2027-01-28; no Google notice was found.
- `omni-sfx` built three real 3 s effects in the trial project; the owner judged them good by ear.
  Other lengths are untried.

## Built so far

- v1: CLI, MCP server, library; `lyria`, `gemini-tts`, `procedural`, `fake`, `lyria-vertex`.
- 2026-12-19: `omni-sfx` provider, `scripts/setup-vertex.sh`, the trial project
  [`projects/last-light`](../projects/last-light/README.md) (all 11 sounds built).

Per-file records are in each project's `assets/` (sidecars, `audio.lock.json`) and in
`~/.local/share/audio-build/` (`history.jsonl`, `usage.jsonl`, `audio/`).
