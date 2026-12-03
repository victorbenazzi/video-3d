# Usado pelos outros scripts: acha o Blender e a pasta do vídeo.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
achar_blender() {
  for b in "${BLENDER:-}" "$(command -v blender || true)" /Applications/Blender.app/Contents/MacOS/Blender "$HOME/Applications/Blender.app/Contents/MacOS/Blender" /snap/bin/blender; do
    [ -n "$b" ] && [ -x "$b" ] && { echo "$b"; return; }
  done
  echo "Blender não encontrado. Instale de https://www.blender.org/download/ ou defina BLENDER=/caminho" >&2; return 1
}
pasta_video() {
  [ -f "$1/cena.py" ] || { echo "não há cena.py em $1" >&2; return 1; }
  (cd "$1" && pwd)
}
# roda a cena e mostra só o que interessa; em erro, mostra o fim do registro
cena() {
  local v="$1"; shift
  local log; log="$(mktemp)"
  "$BL" -b --factory-startup -P "$v/cena.py" -- "$@" 2>&1 | tee "$log" | grep --line-buffered -E "^(PLACA|QUADRO|FIM)" || true
  if ! grep -q "^FIM" "$log" && [[ " $* " != *" --blend "* ]]; then echo "ERRO na cena:" >&2; tail -25 "$log" >&2; rm -f "$log"; return 1; fi
  rm -f "$log"
}
