#!/usr/bin/env bash
# new-episode.sh <slug> <voice-text-file> [9:16|16:9]
# Scaffolds episodios/<slug> with the studio engine + the channel kit, and puts the script in assets/lines.txt.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
STUDIO="${STUDIO:-/root/.claude/plugins/synced/e4efcc85-33a7-47ac-90cd-c0701ad86763_e10ff705-fa31-4bdb-b3c5-2fdb1ecaac38/82436e8d-b5bb-4da5-b372-0309f771299f/skills/animation-studio}"
DIR="$REPO/episodios/$1"
node "$STUDIO/scripts/new-project.js" "$DIR" --format "${3:-9:16}" >/dev/null
mkdir -p "$DIR/assets"
cp "$2" "$DIR/assets/lines.txt"
cp "$REPO/what-if-no-sleep-7-days/.gitignore" "$DIR/.gitignore"
"$REPO/canal/tools/sync-kit.sh" "$DIR"
node "$REPO/canal/tools/vo-prep.js" "$DIR"
# load order: timing + episode layout before the score, the kit after the engine toolkit
sed -i 's#<script src="score.js"></script>#<script src="timing.js"></script>\n<script src="kit/episode.js"></script>\n<script src="score.js"></script>#; s#<script src="film.js"></script>#<script src="kit/kit.js"></script>\n<script src="film.js"></script>#' "$DIR/index.html"
echo "episode ready: $DIR"
