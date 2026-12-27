# Requires: Python 3.10+, pip, PyInstaller
$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

python -m pip install --upgrade pip
python -m pip install -e ".[stems,dev]"
python scripts/fetch_ffmpeg.py

pyinstaller --noconfirm --clean --windowed `
  --name "ClearCutStudio" `
  --add-data "resources/ffmpeg;ffmpeg" `
  --collect-all torch --collect-all torchaudio --collect-all demucs `
  --collect-all librosa --collect-all numpy `
  --hidden-import PySide6.QtSvg `
  clearcut/__main__.py

Write-Host "Built: dist\ClearCutStudio\ClearCutStudio.exe"
