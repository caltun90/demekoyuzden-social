#!/bin/bash
# Cizgi stili kurulumu: Rhubarb Lip Sync (GitHub release), Python paketleri. Tekrar calistirmak guvenli.
set -euo pipefail
D=/home/claude/araclar
if [ ! -x "$D/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb" ]; then
  mkdir -p "$D" && cd "$D"
  curl -sL -o rh.zip https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip
  unzip -q -o rh.zip && rm rh.zip
fi
python3 -c "import cv2, PIL, numpy" 2>/dev/null || python3 -m pip install --break-system-packages opencv-python-headless pillow numpy
echo "cizgi kurulum tamam"
