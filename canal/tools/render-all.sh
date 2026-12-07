#!/usr/bin/env bash
# render-all.sh [episode...]: for each episode: timing from the voice, soundtrack, video, mux, verify, subtitles.
# Put each voice at episodios/<ep>/assets/voice.mp3 first (without it you get a music-only preview).
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
eps=("$@"); [ ${#eps[@]} -eq 0 ] && eps=(short1-water short2-phone short3-moon short4-blackhole short5-coffee long-no-sleep)
for ep in "${eps[@]}"; do
  d="$REPO/episodios/$ep"; echo "== $ep"
  ( cd "$d" && node "$REPO/canal/tools/vo-prep.js" . | head -1 && node song.js | tail -1 \
    && node engine/render.js video 2>&1 | tail -1 && node engine/render.js mux 2>&1 | tail -1 \
    && node engine/render.js verify 2>&1 | tail -2 && node engine/render.js srt 2>&1 | tail -1 ) || echo "!! $ep failed"
done
