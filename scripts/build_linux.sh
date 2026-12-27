#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[stems,dev]"
python3 scripts/fetch_ffmpeg.py

pyinstaller --noconfirm --clean --windowed \
  --name "ClearCutStudio" \
  --add-data "resources/ffmpeg:ffmpeg" \
  --collect-all torch --collect-all torchaudio --collect-all demucs \
  --collect-all librosa --collect-all numpy \
  clearcut/__main__.py

echo "Built: dist/ClearCutStudio/ClearCutStudio"
