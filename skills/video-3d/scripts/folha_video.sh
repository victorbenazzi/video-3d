#!/bin/bash
# Folha de quadros de um vídeo de referência, para analisar ritmo, câmera e luz com uma imagem só.
# folha_video.sh VIDEO.mp4 SAIDA.png [QUANTOS=12] [COLUNAS=6] [INICIO] [FIM]     tempos em segundos; imprime o instante de cada quadro
set -euo pipefail
. "$(dirname "$0")/comum.sh"
N="${3:-12}"; C="${4:-6}"; I="${5:-0}"; F="${6:-$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
i=1; for t in $(python3 -c "print(*[round($I + ($F - 0.1 - $I) * k / max(1, $N - 1), 2) for k in range($N)])"); do
  ffmpeg -v error -y -ss "$t" -i "$1" -frames:v 1 -update 1 "$T/$(printf %04d $i).png"; i=$((i+1)); L="${L:-} ${t}s"; done
ffmpeg -v error -y -i "$T/%04d.png" -vf "scale=240:-2,tile=${C}x$(( (N + C - 1) / C )):padding=4:color=gray" -frames:v 1 -update 1 "$2"
echo "folha: $2"; echo "instantes, na ordem de leitura:$L"
