# Usage

> Legal boundaries: [LEGAL.md](LEGAL.md). Fresh install: [INSTALL.md](INSTALL.md).

## Recommended workflow
1. Open a video you own or are licensed to use.
2. Paste claim timestamps from YouTube Studio / Facebook dashboard.
3. Trim, mute, or replace the claimed segments (Operations page).
4. Export — file is saved next to source with a suffix (`-trimmed.mp4` etc.).
5. Upload **unlisted** first, wait for Content ID scan, check the Copyright tab.
6. Export the signed rights report and keep it for any dispute.

## Claim CSV format
```csv
title,start,end,claimant,type
Song A,00:12,00:47,Label X,audio
Clip B,01:20,01:55,Studio Y,video
```
Times accept seconds (`12.5`), `MM:SS`, or `HH:MM:SS`.

## Operations
| Operation | Effect |
|---|---|
| Trim | Keeps everything except the claim windows; re-encodes. |
| Mute | Zeroes audio in claim windows; video stream-copied. |
| Demucs | Separates vocals from accompaniment; keeps only vocals. |
| Replace audio | Swaps audio for a file you have rights to; optional loop. |
| Loudness | Two-pass EBU R128 normalization to −14 LUFS / −1 dBTP. |
| Metadata | Strips container/stream metadata from a file you own. |
| Remux | Container remux with `+faststart`; lossless, instant. |

## Keyboard
- `Ctrl+O` open media — `Ctrl+Q` quit — drag timeline to scrub

## Usage-time troubleshooting
- **Demucs slow** → CPU is 5–30 min per 10-min video; use a GPU build.
- **Cancel a running job** → select it in the Jobs panel and choose Cancel selected job. FFmpeg/Demucs is asked to stop; incomplete output files are removed where possible. If you close the app with jobs running, you can choose to cancel them before exit.
- **"No claims imported"** → paste CSV in the Claims page first.
