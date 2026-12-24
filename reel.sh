#!/usr/bin/env bash
# Reel animado de lluvia (1080x1920, MP4) desde el mismo JSON del carrusel.
# Uso: ./reel.sh datos/lluvia_AAAA-MM-DD.json [escenas|cuadros]
#   sin segundo argumento -> salida/lluvia/<fecha>/reel.mp4 y reel-portada.png
#   escenas -> una imagen fija por escena · cuadros -> una captura por segundo para revisar
set -euo pipefail
cd "$(dirname "$0")"
json="${1:?Uso: ./reel.sh datos/lluvia_AAAA-MM-DD.json [escenas|cuadros]}"
modo="${2:-video}"
fecha=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['fecha'])" "$json")
salida="salida/lluvia/$fecha"
mkdir -p "$salida"
[ -d reel/node_modules ] || (cd reel && npm install --no-audit --no-fund)
python3 reel/preparar.py "$json" "$salida/reel-props.json"
node reel/render.mjs "$salida/reel-props.json" "$salida" "$modo"
