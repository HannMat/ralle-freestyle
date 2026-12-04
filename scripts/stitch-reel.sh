#!/usr/bin/env bash
# Baut aus den Flow-Originalen: public/img/hero.mp4 (01+02, 0,4 s Blende) und public/img/reel.mp4 (alle 6).
set -euo pipefail
SRC="${1:-$HOME/Documents/ralle-freestyle-assets}"
IMG="$(cd "$(dirname "$0")/.." && pwd)/public/img"
mkdir -p "$IMG"

have=()
for n in 01 02 03 04 05 06; do
  [ -f "$SRC/film-$n-original.mp4" ] && have+=("$n")
done
echo "vorhanden: ${have[*]}"
[ ${#have[@]} -ge 2 ] || { echo "zu wenige Clips" >&2; exit 1; }

# Hero: zwei Clips, je 7,6 s, weich geblendet (15,2 s)
ffmpeg -y -v error -i "$SRC/film-01-original.mp4" -i "$SRC/film-02-original.mp4" \
  -filter_complex "[0:v]scale=960:540,setsar=1,fps=24,trim=0:7.6,setpts=PTS-STARTPTS[a];\
[1:v]scale=960:540,setsar=1,fps=24,trim=0:7.6,setpts=PTS-STARTPTS[b];\
[a][b]xfade=transition=fade:duration=0.4:offset=7.2[v]" -map "[v]" -an \
  -c:v libx264 -preset slow -crf 28 -g 12 -keyint_min 12 -sc_threshold 0 \
  -pix_fmt yuv420p -movflags +faststart "$IMG/hero.mp4"
ffmpeg -y -v error -ss 0.4 -i "$IMG/hero.mp4" -frames:v 1 -vf scale=960:-2 -c:v libwebp -quality 72 "$IMG/hero.webp"

# Showreel: alle sechs, 960x540 (45,6 s)
args=(); filters=""; i=0
for n in "${have[@]}"; do
  args+=(-i "$SRC/film-$n-original.mp4")
  filters+="[$i:v]scale=960:540,setsar=1,fps=24,trim=0:7.6,setpts=PTS-STARTPTS[v$i];"
  i=$((i+1))
done
inputs=""; for k in $(seq 0 $((i-1))); do inputs+="[v$k]"; done
filters+="${inputs}concat=n=$i:v=1:a=0[v]"
ffmpeg -y -v error "${args[@]}" -filter_complex "$filters" -map "[v]" -an \
  -c:v libx264 -preset slow -crf 28 -g 12 -keyint_min 12 -sc_threshold 0 \
  -pix_fmt yuv420p -movflags +faststart "$IMG/reel.mp4"
ffmpeg -y -v error -ss 2 -i "$IMG/reel.mp4" -frames:v 1 -vf scale=960:-2 -c:v libwebp -quality 74 "$IMG/reel.webp"

# Die beiden Einzelbuehnen: Skills = Clip 03 (Technik-Nahaufnahme), Buehne = Clip 05 (Neon-Regen)
[ -f "$SRC/film-03-original.mp4" ] && "$(dirname "$0")/encode.sh" "$SRC/film-03-original.mp4" "$IMG/film-02.mp4" 7.8
[ -f "$SRC/film-05-original.mp4" ] && "$(dirname "$0")/encode.sh" "$SRC/film-05-original.mp4" "$IMG/film-04.mp4" 7.8

rm -f "$IMG"/looks-*.mp4
echo "fertig:"; ls -la "$IMG"/*.mp4
