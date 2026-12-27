# ClearCut Studio

<p align="center">
  <strong>A professional desktop workspace for rights-respecting video and audio cleanup.</strong><br>
  Prepare edits, manage claim timestamps, and maintain an auditable record for media you own or are licensed to use.
</p>

<p align="center">
  <a href="https://github.com/ShadatBD401/clearcut-studio/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/ShadatBD401/clearcut-studio/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-green"></a>
</p>

## Overview

ClearCut Studio is a native desktop application built with Python, PySide6, FFmpeg, and an optional Demucs audio-separation backend. It helps creators prepare compliant edits and keep a local record of the sources, licenses, and transformations associated with a project.

## Capabilities

| Workspace | What it provides |
|---|---|
| Source | Inspect supported video and audio files |
| Claims | Import claim time ranges from CSV and review them on a timeline |
| Operations | Trim, mute, replace audio, normalize loudness, remux, and process stems |
| Rights | Maintain a locally stored, digitally signed activity ledger |
| Jobs | Run media operations in background threads and track progress |

Additional capabilities include waveform visualization, dark and light themes, metadata removal from your own media, and JSON rights-report export.

## Important rights and safety boundaries

ClearCut Studio **does not remove copyright claims** and cannot guarantee that a platform will accept a dispute or that an edited upload will be claim-free. It is not designed to bypass Content ID, Rights Manager, watermarking, or other rights-enforcement systems.

Use it only with media you own or are authorized to edit. When you have a valid ownership or license basis, use the relevant platform's official dispute process and provide your supporting documentation.

## Quick start

### Requirements

- Python 3.10 or newer (Python 3.12 recommended)
- FFmpeg and FFprobe (the helper script can fetch supported builds)
- Windows, Linux, or macOS environment capable of running Qt

### Windows (PowerShell)

```powershell
git clone https://github.com/ShadatBD401/clearcut-studio.git
cd clearcut-studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts\fetch_ffmpeg.py
python -m clearcut
```

### Linux / macOS

```bash
git clone https://github.com/ShadatBD401/clearcut-studio.git
cd clearcut-studio
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts/fetch_ffmpeg.py
python -m clearcut
```

Optional AI stem separation:

```bash
pip install -e ".[stems]"
```

## Documentation

- [Installation and troubleshooting](docs/INSTALL.md)
- [User guide and supported workflows](docs/USAGE.md)
- [Architecture and extension guide](docs/ARCHITECTURE.md)
- [Legal and ethical boundaries](docs/LEGAL.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Development

```bash
pip install -e ".[dev]"
ruff check .
pytest -q
```

The CI workflow is intended to test supported Python versions on Windows and Linux. Please run the checks locally before opening a pull request.

## Product maturity

This repository is under active development. Treat it as a pre-release project until the complete CI matrix is green, packaged installers have been tested on clean machines, signing-key backup and recovery have been documented, and real application screenshots and release artifacts are published. Do not assume that a source checkout is equivalent to a commercially supported binary release.

## Screenshots

Real application screenshots will be added here after a verified desktop build is available. No mock screenshots are presented as working product features.

## License

MIT. See [LICENSE](LICENSE).
