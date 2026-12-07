#!/bin/bash
# Prepara un contenedor nuevo para producir videos: dependencias, fuentes, voz y relieve.
# Uso: bash canal_mapas/instalar.sh   (desde la raíz del repo; se puede correr varias veces)
set -e
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"

pip install -q kokoro-onnx soundfile scipy pycairo pillow numpy cairosvg requests

mkdir -p ~/.fonts
cp "$RAIZ"/canal_mapas/fonts/*.ttf ~/.fonts/
fc-cache -f >/dev/null

# Voz Kokoro (~350 MB). canal_gta6/tts es donde la buscan los dos canales.
TTS="$RAIZ/canal_gta6/tts"
mkdir -p "$TTS"
URL=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$TTS/$f" ] || curl -sSfL -o "$TTS/$f" "$URL/$f"
done

# Relieve sombreado de Natural Earth (opcional: necesita naciscdn.org en la red del entorno).
REL="$RAIZ/canal_mapas/data/relieve"
if [ ! -s "$REL/SR_50M.tif" ]; then
  mkdir -p "$REL"
  if curl -sSfL -o /tmp/SR_50M.zip https://naciscdn.org/naturalearth/50m/raster/SR_50M.zip; then
    python3 -c "import zipfile,sys; z=zipfile.ZipFile('/tmp/SR_50M.zip'); [z.extract(n, sys.argv[1]) for n in z.namelist() if n.endswith('SR_50M.tif')]" "$REL"
    find "$REL" -name SR_50M.tif -not -path "$REL/SR_50M.tif" -exec mv {} "$REL/" \;
    rm -f /tmp/SR_50M.zip
  else
    echo "relieve: naciscdn.org no responde; los mapas salen sin relieve"
  fi
fi
echo "listo"
