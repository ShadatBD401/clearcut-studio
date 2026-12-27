# Installation

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.10 or newer | 3.12 recommended |
| FFmpeg + FFprobe | Fetched automatically by `scripts/fetch_ffmpeg.py` |
| (Optional) CUDA 12 + GPU | Only for the Demucs music separation feature |

## Linux (Debian / Ubuntu)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip \
                    libegl1 libxkbcommon-x11-0 libxcb-cursor0 \
                    libxcb-xinerama0 libxcb-icccm4 libxcb-image0 \
                    libxcb-keysyms1 libxcb-render-util0 libdbus-1-3
git clone https://github.com/<you>/clearcut-studio.git
cd clearcut-studio
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/fetch_ffmpeg.py
python -m clearcut
