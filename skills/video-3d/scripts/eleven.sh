#!/bin/bash
# ElevenLabs: efeito, voz e música. Sem --gerar só confere o pedido e mostra o que seria feito: não gasta créditos.
#   eleven.sh saldo               créditos usados e limite do período (grátis)
#   eleven.sh vozes [pt]          vozes que já estão na conta (grátis)
#   eleven.sh biblioteca [pt]     vozes públicas da ElevenLabs no idioma (grátis)
#   eleven.sh efeito SAIDA.mp3 SEGUNDOS "short dry bubble pop, clean UI"      [--gerar]
#   eleven.sh voz    SAIDA.mp3 ID_DA_VOZ texto.txt [VELOCIDADE=1.0]           [--gerar]   grava também SAIDA.json com o tempo das palavras
#   eleven.sh musica SAIDA.mp3 SEGUNDOS "warm minimal electronic, builds..."  [--gerar]
# IDIOMA=en troca o idioma da voz (padrão pt).
set -euo pipefail
. "$(dirname "$0")/comum.sh"
G=--dry-run; A=(); for x in "$@"; do [ "$x" = --gerar ] && G="" || A+=("$x"); done
set -- "${A[@]}"
[ -n "$G" ] && [[ "$1" != vozes && "$1" != biblioteca && "$1" != saldo ]] && echo "CONFERÊNCIA, sem gastar. Acrescente --gerar depois do ok."
case "$1" in
  saldo) elevenlabs user subscription get --format json | python3 -c '
import json, sys
d = json.load(sys.stdin); u, l = d["character_count"], d["character_limit"]
print("plano", d["tier"] + ":", u, "de", l, "créditos usados, restam", l - u)' ;;
  vozes|biblioteca)
    if [ "$1" = vozes ]; then R=(voices search --language "${2:-pt}" --page-size 30); else R=(voices get_shared --language "${2:-pt}" --page-size 30); fi
    elevenlabs "${R[@]}" --format json | python3 -c '
import json, sys
for v in json.load(sys.stdin)["voices"]:
    l = v.get("labels") or v
    print(v["voice_id"], v["name"], "|", ", ".join(str(l[k]) for k in ("gender", "age", "accent", "descriptive", "use_case") if l.get(k)))' ;;
  efeito) elevenlabs text-to-sound-effects convert --text "$4" --duration-seconds "$3" --prompt-influence 0.5 --output-format mp3_44100_128 -o "$2" $G ;;
  musica)
    B=$(python3 -c 'import json,sys; print(json.dumps({"prompt":sys.argv[1],"music_length_ms":int(float(sys.argv[2])*1000),"force_instrumental":True}))' "$4" "$3")
    elevenlabs music compose --json "$B" --output-format mp3_44100_128 -o "$2" $G ;;
  voz)
    echo "caracteres: $(python3 -c 'import sys; print(len(open(sys.argv[1]).read().strip()))' "$4") (cerca de 1 crédito cada)"
    B=$(IDIOMA="${IDIOMA:-pt}" python3 -c 'import json,os,sys; print(json.dumps({"text":open(sys.argv[1]).read().strip(),"model_id":"eleven_v4","language_code":os.environ["IDIOMA"],"voice_settings":{"stability":0.45,"similarity_boost":0.8,"style":0.35,"speed":float(sys.argv[2])}}))' "$4" "${5:-1.0}")
    J="${2%.*}.json"; R=(elevenlabs text-to-speech convert_with_timestamps --params "{\"voice_id\":\"$3\",\"output_format\":\"mp3_44100_128\"}" --json "$B" --format json)
    if [ -n "$G" ]; then "${R[@]}" $G; exit; fi
    "${R[@]}" > "$J.bruto"
    python3 - "$J.bruto" "$2" "$J" <<'PY'
import base64, json, os, sys
d = json.load(open(sys.argv[1]))
if "audio_base64" not in d: sys.exit("a voz falhou: " + json.dumps(d)[:400])
open(sys.argv[2], "wb").write(base64.b64decode(d["audio_base64"]))
a, pal, cur = d["alignment"], [], None
for c, i, f in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
    if c.isspace(): cur = None; continue
    if cur is None: cur = dict(w="", s=round(i, 3), e=0); pal.append(cur)
    cur["w"] += c; cur["e"] = round(f, 3)
json.dump(pal, open(sys.argv[3], "w"), ensure_ascii=False)
os.remove(sys.argv[1])
print(" ".join(f'{p["w"]}@{p["s"]:.2f}' for p in pal))
PY
    ;;
  *) echo "uso: eleven.sh saldo|vozes|biblioteca|efeito|voz|musica ..." >&2; exit 1 ;;
esac
[ -n "$G" ] || [ ! -f "${2:-/x}" ] || echo "$2: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$2")s"
