#!/bin/bash
# Reserva: render final numa GPU do Colab, em lotes baixados na hora. Se cair, é só rodar de novo.
# render_colab.sh VIDEO [GPU=L4] [AMOSTRAS=128] [QUADROS]      GPU: T4 (lenta), L4, G4. O Colab não garante vaga em nenhuma.
# Encerra a sessão no fim. Se o comando for interrompido à força, confira com: colab sessions
set -uo pipefail
. "$(dirname "$0")/comum.sh"
V="$(pasta_video "$1")" || exit 1; GPU="${2:-L4}"; A="${3:-128}"; LOTE=25; S="video3d-$$"
L=$(python3 "$AQUI/quadros.py" "$V" falta "$V/final" --quadros "${4:-}" --ajuste "$A") || exit 1
IFS=, read -ra falta <<<"$L"
echo "quadros que faltam: ${#falta[@]}"; [ ${#falta[@]} -eq 0 ] && exit 0
echo "saldo antes:"; colab usage
T="$(mktemp -d)"
trap 'echo "encerrando a sessão"; colab stop -s "$S"; colab sessions; colab usage; rm -rf "$T"' EXIT
colab new -s "$S" --gpu "$GPU" || exit 1
P=(cena.py kit); [ -d "$V/arquivos" ] && P+=(arquivos)
COPYFILE_DISABLE=1 tar -C "$V" --exclude __pycache__ -cf "$T/cena.tar" "${P[@]}" && colab upload -s "$S" "$T/cena.tar" /content/cena.tar || exit 1
for ((i = 0; i < ${#falta[@]}; i += LOTE)); do
  lista=$(IFS=,; echo "${falta[*]:i:LOTE}")
  colab exec -s "$S" -f "$AQUI/colab_remoto.py" --timeout 3000 --env "AJUSTE=--placa OPTIX --amostras $A --escala 100 --saida /content/quadros --quadros $lista" || exit 1
  colab download -s "$S" /content/lote.tar "$T/lote.tar" && tar -xf "$T/lote.tar" -C "$V/final" || exit 1
  echo "prontos: $(ls "$V"/final/[0-9]*.png | wc -l)"
done
