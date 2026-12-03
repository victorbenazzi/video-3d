#!/bin/bash
# novo.sh video PASTA            cria um vídeo: cena, som, roteiro e uma cópia do kit (o vídeo não depende da skill para abrir no futuro)
# novo.sh projeto PASTA          cria a pasta da marca com AGENTS.md, CLAUDE.md e os modelos, sem tocar no que já existe
set -euo pipefail
. "$(dirname "$0")/comum.sh"
M="$AQUI/../assets/modelos"; D="${2:?uso: novo.sh video|projeto PASTA}"
copia() { if [ -e "$2" ]; then echo "mantido: $2"; else cp "$1" "$2"; echo "criado:  $2"; fi; }
case "$1" in
  video)
    mkdir -p "$D/arquivos" "$D/sons"
    [ -d "$D/kit" ] || cp -R "$AQUI/../assets/kit" "$D/kit"
    rm -rf "${D:?}/kit/__pycache__"
    for a in cena.py som.py roteiro.md; do copia "$M/$a" "$D/$a"; done ;;
  projeto)
    mkdir -p "$D"/{estudio,referencias,personagens,videos}
    for a in AGENTS.md CLAUDE.md; do
      if [ -e "$D/$a" ]; then echo "já existe $D/$a: acrescente a seção de vídeo 3D à mão, sem apagar nada (modelo em $M/${a%.md}.modelo.md)"; else cp "$M/${a%.md}.modelo.md" "$D/$a"; echo "criado:  $D/$a"; fi
    done
    for a in marca.md estilo.md ferramentas.md aprendizados.md; do copia "$M/$a" "$D/estudio/$a"; done ;;
  *) echo "uso: novo.sh video|projeto PASTA" >&2; exit 1 ;;
esac
