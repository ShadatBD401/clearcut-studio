# ClearCut Studio

<p align="center">
  <strong>A professional desktop workspace for rights-respecting video and audio cleanup.</strong><br>
  Prepare edits, manage claim timestamps, and maintain an auditable record for media you own or are licensed to use.
</p>

<p align="center">
  <a href="https://github.com/ShadatBD401/clearcut-studio/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/ShadatBD401/clearcut-studio/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/ShadatBD401/clearcut-studio/releases"><img alt="GitHub Releases" src="https://img.shields.io/github/v/release/ShadatBD401/clearcut-studio?display_name=tag"></a>
  <a href="https://github.com/ShadatBD401/clearcut-studio/releases"><img alt="Release downloads" src="https://img.shields.io/github/downloads/ShadatBD401/clearcut-studio/total"></a>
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

## Resolve claims on your own or authorized media

ClearCut Studio is designed for creators working with video and audio they own or are explicitly authorized to edit. Its claim-cleanup workflow helps prepare a corrected copy for submission through the platform's normal review process:

1. Open your original media and import the claim time ranges from a supported CSV.
2. Review the marked intervals on the timeline.
3. Choose the appropriate edit: trim the claimed section, mute its audio, replace the audio with a track you have permission to use, or separate music from dialogue when the optional Demucs backend is installed.
4. Export the corrected media and keep the signed rights ledger / JSON report as supporting documentation.
5. Submit the corrected file or a dispute through the relevant platform tools. Only the platform can decide whether a claim is released.

These features do not guarantee that a platform will release a claim. They are editing and documentation tools for your own or authorized content, not tools for using someone else's work without permission.

## ⚠️ What this tool **cannot** do

ClearCut Studio **does not remove copyright claims**. A claim is a legal determination made by a platform — no local software can delete it. The legitimate paths to clearing a claim are:

1. **Remove** the claimed segment (trim), **mute** it, or **replace** it with audio you have the right to use.
2. **Dispute** with proof of ownership or license (YouTube Studio / Facebook Professional Dashboard).

ClearCut Studio accelerates path 1 and produces the evidence file for path 2. It does not, and is not designed to, defeat Content ID, Rights Manager, or any other detection system, and it does not remove other people's watermarks or rights-management information.

If you are looking for a tool to upload someone else's content without permission: **this is not it**, and doing so violates the Terms of Service of every major platform plus the copyright laws of most jurisdictions.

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
- [Release and package publishing](docs/RELEASING.md)
- [GitHub repository About panel setup](docs/GITHUB_REPOSITORY_SETUP.md)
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
