#!/bin/bash
# Junta quadros numa imagem só, para revisar gastando pouco.
# folha.sh PASTA SAIDA.png [QUANTOS=12] [COLUNAS=6] [INICIO-FIM]     imprime os números na ordem de leitura
set -euo pipefail
. "$(dirname "$0")/comum.sh"
P="$(cd "$1" && pwd)"; S="$2"; N="${3:-12}"; C="${4:-6}"; R="${5:-}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
LISTA=$(python3 - "$P" "$N" "$R" <<'PY'
import sys, glob, os
p, n, r = sys.argv[1], int(sys.argv[2]), sys.argv[3]
q = sorted(int(os.path.basename(a)[:4]) for a in glob.glob(p + "/[0-9][0-9][0-9][0-9].png"))
if r:
    a, b = map(int, r.split("-")); q = [x for x in q if a <= x <= b]
if not q: sys.exit("nenhum quadro em " + p)
print(*(q if len(q) <= n else sorted({q[round(i * (len(q) - 1) / (n - 1))] for i in range(n)})))
PY
)
i=1; for q in $LISTA; do cp "$P/$(printf %04d "$q").png" "$T/$(printf %04d $i).png"; i=$((i+1)); done
T_N=$((i-1)); [ $T_N -lt "$C" ] && C=$T_N
ffmpeg -v error -y -i "$T/%04d.png" -vf "scale=240:-2,tile=${C}x$(( (T_N + C - 1) / C )):padding=4:color=gray" -frames:v 1 -update 1 "$S"
echo "folha: $S"; echo "quadros, da esquerda para a direita, de cima para baixo: $LISTA"
