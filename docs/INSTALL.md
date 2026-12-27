# Installation

> Once installed, see [USAGE.md](USAGE.md). Project structure: [ARCHITECTURE.md](ARCHITECTURE.md).

## Prerequisites
| Requirement | Notes |
|---|---|
| Python 3.10+ | 3.12 recommended |
| FFmpeg + FFprobe | auto-fetched by `scripts/fetch_ffmpeg.py` |
| Optional: CUDA GPU | only for Demucs music separation |

## Quick start (Linux / macOS)
```bash
git clone <repo> && cd clearcut-studio
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/fetch_ffmpeg.py
python -m clearcut
```

## Quick start (Windows)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
python scripts\fetch_ffmpeg.py
python -m clearcut
```

## Optional: stem separation
```bash
pip install -e ".[stems]"
```

## Run tests / lint
```bash
pytest -q
ruff check .
```

## Build distributables
- Windows: `powershell -File scripts/build_windows.ps1`
- Linux: `bash scripts/build_linux.sh` or `bash scripts/make_appimage.sh`

## Install-time troubleshooting
- **FFmpeg not found** → run `python scripts/fetch_ffmpeg.py`.
- **`libxcb-cursor0` error on Linux** → `sudo apt install libxcb-cursor0`.
- **`QT_QPA_PLATFORM` error on Wayland** → `QT_QPA_PLATFORM=xcb python -m clearcut`.
- **Demucs install fails** → check your Python/torch CUDA wheel pair.
