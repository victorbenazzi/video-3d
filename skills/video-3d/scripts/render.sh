#!/bin/bash
# Render nesta máquina, de graça. Do mais barato ao mais caro:
#   render.sh parado VIDEO [AMOSTRAS] [ESCALA]   uma imagem da pose inicial            (padrão 48 amostras, 50%)
#   render.sh poses  VIDEO 1,40,75,110           só esses quadros, em previa/          (24 amostras, 40%)
#   render.sh previa VIDEO [60-90]               o vídeo todo, ou refaz só esse trecho (24 amostras, 40%)
#   render.sh final  VIDEO [AMOSTRAS] [60-90]    formato final em final/               (64 amostras, 100%; demora)
#   render.sh blend  VIDEO                       salva cena.blend para abrir no Blender
set -euo pipefail
. "$(dirname "$0")/comum.sh"
MODO="$1"; V="$(pasta_video "$2")"; BL="$(achar_blender)"; Q="python3 $AQUI/quadros.py"
case "$MODO" in
  parado) cena "$V" --parado "$V/parado.png" --amostras "${3:-48}" --escala "${4:-50}"; echo "$V/parado.png" ;;
  poses)  rm -rf "${V:?}/poses"; cena "$V" --saida "$V/poses" --quadros "${3:?quadros, ex.: 1,40,75}" --amostras 24 --escala 40; "$AQUI/folha.sh" "$V/poses" "$V/poses.png" ;;
  previa)
    if [ -n "${3:-}" ]; then L=$($Q "$V" falta "$V/previa" --refazer "$3"); else rm -rf "${V:?}/previa"; L=$($Q "$V" falta "$V/previa"); fi
    cena "$V" --saida "$V/previa" --quadros "$L" --amostras 24 --escala 40 ;;
  final)
    A="${3:-64}"; if [ -n "${4:-}" ]; then L=$($Q "$V" falta "$V/final" --refazer "$4" --ajuste "$A"); else L=$($Q "$V" falta "$V/final" --ajuste "$A"); fi
    [ -n "$L" ] || { echo "nada a fazer"; exit 0; }
    cena "$V" --saida "$V/final" --quadros "$L" --amostras "$A" --escala 100 ;;
  blend)  cena "$V" --blend "$V/cena.blend"; echo "$V/cena.blend" ;;
  *) echo "modo desconhecido: $MODO" >&2; exit 1 ;;
esac
