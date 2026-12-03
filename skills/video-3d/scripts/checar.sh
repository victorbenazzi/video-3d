#!/bin/bash
# Mostra o que já está instalado. Só lê: não instala nem gasta nada.
. "$(dirname "$0")/comum.sh"
linha() { printf "%-22s %-10s %s\n" "$1" "$2" "$3"; }
echo "OBRIGATÓRIO (prévia e montagem, tudo grátis)"
if B=$(achar_blender 2>/dev/null); then linha Blender ok "$("$B" --version 2>/dev/null | head -1)  (kit testado na 5.3)"; else linha Blender FALTA "blender.org/download"; fi
command -v ffmpeg >/dev/null && linha FFmpeg ok "$(ffmpeg -version | head -1 | cut -d' ' -f3)" || linha FFmpeg FALTA "Mac: brew install ffmpeg"
command -v python3 >/dev/null && linha Python ok "$(python3 --version)" || linha Python FALTA "python.org"
echo "OPCIONAL: render final na nuvem"
if command -v modal >/dev/null; then
  [ -f "$HOME/.modal.toml" ] && linha Modal ok "com login" || linha Modal "sem login" "modal token new"
else linha Modal "não tem" "uv tool install modal && modal token new"; fi
command -v colab >/dev/null && linha "Colab (reserva)" ok "" || linha "Colab (reserva)" "não tem" "uv tool install google-colab-cli"
echo "OPCIONAL: voz, efeitos e música"
command -v elevenlabs >/dev/null && linha "ElevenLabs CLI" ok "$(elevenlabs --version 2>/dev/null)" || linha "ElevenLabs CLI" "não tem" "o som sintetizado do kit funciona sem ela"
