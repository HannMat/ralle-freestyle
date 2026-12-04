#!/usr/bin/env bash
# Einzelnen Flow-Clip auf Web-Fassung bringen (960x540, stumm, feste Keyframes fuer Scrub).
set -euo pipefail
src="${1:?Quellclip fehlt}"; out="${2:?Zielpfad fehlt}"; dur="${3:-7.8}"
ffmpeg -y -v error -threads 2 -i "$src" -t "$dur" -an \
  -vf 'scale=960:-2,setsar=1,fps=24' \
  -c:v libx264 -preset medium -crf 26 -g 12 -keyint_min 12 -sc_threshold 0 \
  -pix_fmt yuv420p -movflags +faststart "$out"
ffmpeg -y -v error -ss 0.4 -i "$out" -frames:v 1 -vf scale=960:-2 -c:v libwebp -quality 72 "${out%.mp4}.webp"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -show_entries format=duration \
  -of default=nw=1 "$out"
