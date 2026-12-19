#!/usr/bin/env bash
# Point audio-build at a Google Cloud project for lyria-vertex. Run after both gcloud logins
# (docs/setup-checklist.md). Makes no paid call; it does enable an API on the project.
set -euo pipefail

PROJECT="${1:?usage: scripts/setup-vertex.sh PROJECT_ID [LOCATION]}"
LOCATION="${2:-us-central1}"
CONFIG="$HOME/.config/audio-build/config.toml"
# Both are written into a TOML file, so keep them plain.
[[ "$PROJECT" =~ ^[a-z0-9][a-z0-9.:-]*$ ]] || { echo "Invalid project id" >&2; exit 2; }
[[ "$LOCATION" =~ ^[a-z0-9-]+$ ]] || { echo "Invalid location" >&2; exit 2; }

gcloud services enable aiplatform.googleapis.com --project "$PROJECT"
gcloud auth application-default set-quota-project "$PROJECT"

if grep -qs '^\[providers\.lyria-vertex\]' "$CONFIG"; then
  echo "$CONFIG already has [providers.lyria-vertex]; left unchanged. Check its project."
else
  mkdir -p "$(dirname "$CONFIG")"
  printf '\n[providers.lyria-vertex]\nproject = "%s"\nlocation = "%s"\n' \
    "$PROJECT" "$LOCATION" >> "$CONFIG"
  echo "Added [providers.lyria-vertex] to $CONFIG"
fi
echo "Done. Check with: uv run audio-build doctor"
