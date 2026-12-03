#!/bin/bash
# Junta quadros e som (volume em -14 LUFS) num MP4 no formato final da cena.
# montar.sh VIDEO previa|final SAIDA.mp4
set -euo pipefail
. "$(dirname "$0")/comum.sh"
V="$(pasta_video "$1")"; Q="$V/$2"; mkdir -p "$(dirname "$3")"; OUT="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
read -r N FPS W H <<<"$(python3 "$AQUI/quadros.py" "$V" info)"
F=""; for i in $(seq 1 "$N"); do [ -f "$Q/$(printf %04d "$i").png" ] || F="$F $i"; done
[ -z "$F" ] || { echo "faltam quadros em $Q:$F" >&2; exit 1; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
python3 "$V/som.py" "$T/som.wav"
# duas passagens: mede o volume e depois aplica um ganho fixo, sem achatar os impactos
L="loudnorm=I=-14:TP=-1.5:LRA=11"
M=$(ffmpeg -hide_banner -i "$T/som.wav" -af "$L:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | sed -n "s/.*\"$1\" : \"\([^\"]*\)\".*/\1/p"; }
ffmpeg -v error -y -framerate "$FPS" -i "$Q/%04d.png" -i "$T/som.wav" -frames:v "$N" \
  -vf "scale=$W:$H:flags=lanczos,format=yuv420p" \
  -af "$L:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000" \
  -c:v libx264 -crf 16 -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 192k -ac 2 -movflags +faststart "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact "$OUT"
echo "$OUT"
