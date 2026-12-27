# Changelog

All notable changes to ClearCut Studio are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] - 2026-01-01

### Added
- First public release
- Import claim timestamps from CSV (YouTube Studio / Facebook export format)
- Timeline + waveform preview
- Trim / mute claimed segments via FFmpeg `filter_complex`
- Stem separation (vocals / accompaniment) via Demucs
- Loudness normalization to EBU R128 (`-14 LUFS`)
- Own-file metadata scrubbing
- Signed rights ledger (Ed25519) with JSON export
- Dark and light themes
- Background job queue with per-job progress and safe shutdown protection
- Windows `.exe` and Linux AppImage build scripts
