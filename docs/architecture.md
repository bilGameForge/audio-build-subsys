# Architecture

audio-build turns a request (kind, prompt, output settings) into an audio file with a record of how
it was made. The CLI, MCP server and Python library are thin layers over one core.

![Architecture overview](assets/diagrams/architecture.svg)

## Components

```mermaid
flowchart TD
    CLI["CLI: audio-build"] --> API
    MCP["MCP server: audio-build-mcp"] --> API
    PY["Your Python code"] --> API
    API["api.py"] --> GEN["core/generate.py"]
    API --> BUILD["core/build.py"]
    API --> ASSIST["assist: draft, review"]
    BUILD --> GEN
    GEN --> ROUTER["router"]
    ROUTER --> REG["provider registry"]
    REG --> ONLINE["lyria, gemini-tts, omni-sfx, lyria-vertex"]
    REG --> OFFLINE["procedural, fake"]
    GEN --> POST["post-processing"]
    GEN --> FILES["audio + .audio.json"]
    GEN --> LEDGER["usage.jsonl, history.jsonl, audio/"]
    ASSIST --> LEDGER
```

| Module | Responsibility |
|---|---|
| `cli.py`, `mcp_server.py` | Parse input, call `api.py`, format output and errors |
| `api.py` | The library surface: generate, plan, build, process, probe, draft, review, usage |
| `core/generate.py` | One request from routing to saved file |
| `core/build.py` | Manifest builds and the lock file |
| `core/router.py` | Provider choice |
| `core/post.py`, `core/audio.py` | Trim, loop, loudness, encoding, measurement |
| `core/budget.py`, `core/usage.py` | Call and spend caps; ledger and history |
| `core/paths.py`, `core/provenance.py` | Output confinement, atomic writes, sidecars |
| `providers/` | One adapter per service, loaded on first use |
| `assist/` | Prompt drafting and audio review with Gemini |

## One generation

```mermaid
sequenceDiagram
    participant S as Surface
    participant G as generate
    participant B as Budget
    participant P as Provider
    participant L as Ledger
    participant D as Disk
    S->>G: AudioRequest
    G->>G: route, resolve output paths
    G->>B: check_and_reserve(estimate)
    B-->>G: ok, or budget_exceeded
    G->>P: generate()
    alt the call fails and may have been billed
        P-->>G: error
        G->>L: record with unknown cost
    else audio returned
        P-->>G: raw audio
        G->>L: keep audio, record call
        G->>G: post-process
        G->>D: audio and sidecar
        G->>L: archive to history.jsonl
    end
    G-->>S: results or typed error
```

Retryable provider errors (HTTP 429 and 5xx) are tried up to 3 times, with 1 s then 2 s between
tries. Each retry takes another slot from the call budget.

## Design rules

- A provider you name is never silently replaced by another.
- Output paths are checked before money is spent.
- Audio and its sidecar are written together, or neither is.
- Every paid call is recorded, however it ends.
- Optional SDKs are imported only when their provider is used.

## Where to read next

[Generation and routing](subsystems/generation.md) · [Manifest builds](subsystems/manifest-builds.md) ·
[Records and costs](subsystems/records-and-costs.md) · [Security](subsystems/security.md) ·
Diagram sources: [ascii](diagrams/ascii_architecture.txt), [mermaid](diagrams/architecture.mmd),
[draw.io](diagrams/architecture.drawio)
