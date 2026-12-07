#!/usr/bin/env bash
# sync-kit.sh [episode-dir...]: copies canal/kit/*.js into each episode (the render server only serves files inside a project).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
dirs=("$@"); [ ${#dirs[@]} -eq 0 ] && dirs=("$REPO"/episodios/*/)
for d in "${dirs[@]}"; do mkdir -p "$d/kit"; cp "$REPO"/canal/kit/*.js "$d/kit/"; done
