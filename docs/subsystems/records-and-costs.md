# Records and costs

## Files

| File | Where | Holds |
|---|---|---|
| `<name>.<fmt>.audio.json` | beside each output | Provider, model, prompt, cost, watermark, license, processing |
| `audio.lock.json` | manifest output folder | What each asset was built from |
| `usage.jsonl` | `~/.local/share/audio-build/` | One line per paid call, failed ones included |
| `history.jsonl` | same | Every file written, and every paid call that built nothing |
| `audio/` | same | Paid audio as returned, before processing |

Back up that folder and keep sidecars with their audio. Nothing prunes `audio/`.

## Cost figures

Costs are estimates from list prices, not your bill. A call that may have been charged (timeout,
server error) is recorded with an unknown cost, never zero.

## Limits that stop spending

| Limit | Set with | Effect |
|---|---|---|
| Per request | `--max-cost` / `max_cost_usd` | Refused before the call |
| Per build | `max_cost_usd` in the manifest or `--max-cost` | The whole build is refused |
| Calls per process | `max_calls` (default 50) or `AUDIO_BUILD_MAX_CALLS` | Refused after that many |

The monthly allowance (`[allowances] api_credits_usd`, default 100) **only warns**, from 80 %.
It does not block anything. Set a budget with your billing account if you need a hard stop.
`draft` and `review` have no `--max-cost`; they count against the call limit.
