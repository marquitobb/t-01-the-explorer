#!/usr/bin/env bash
# Sube el firmware de MicroPython al ESP32-C3.
# Uso: ./deploy.sh [puerto]   (por defecto detecta el puerto solo)
set -euo pipefail

PORT="${1:-auto}"
cd "$(dirname "$0")/firmware"

echo ">> Instalando driver ssd1306 (solo la primera vez hace falta)"
mpremote connect "$PORT" mip install ssd1306

echo ">> Copiando firmware"
mpremote connect "$PORT" cp config.py util.py drive.py eyes.py main.py :

echo ">> Reiniciando"
mpremote connect "$PORT" reset
echo "Listo. Para ver los mensajes: mpremote connect $PORT repl"
