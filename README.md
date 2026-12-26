# ClearCut Studio

**A desktop studio for creators who want to clean up video they *own or are licensed to use*.**

ClearCut Studio helps you:

- **Import claim timestamps** from YouTube Studio or Facebook Professional Dashboard
- **Trim, mute, or replace** exactly those segments (without re-uploading)
- **Separate music from dialogue** (stem separation via Demucs) so you can
  keep speech and ambience while replacing a licensed track
- **Replace audio** with tracks from your own royalty-free library
- **Normalize loudness** to `-14 LUFS` (YouTube recommended)
- **Strip your own metadata** (GPS, device serials) for privacy
- **Keep a signed rights log** — a tamper-evident JSON record of every source,
  license, and edit, ready to attach to a dispute

---

## ⚠️ What this tool **cannot** do

ClearCut Studio **does not remove copyright claims**. A claim is a legal
determination made by a platform — no local software can delete it. The
legitimate paths to clearing a claim are:

1. **Remove** the claimed segment (trim), **mute** it, or **replace** it with
   audio you have the right to use.
2. **Dispute** with proof of ownership or license (YouTube Studio / Facebook
   Professional Dashboard).

ClearCut Studio accelerates path 1 and produces the evidence file for path 2.
It does not, and is not designed to, defeat Content ID, Rights Manager, or any
other detection system, and it does not remove other people's watermarks or
rights-management information.

If you are looking for a tool to upload someone else's content without
permission: **this is not it**, and doing so violates the Terms of Service of
every major platform plus the copyright laws of most jurisdictions.

---

## Quick start

```bash
git clone https://github.com/<you>/clearcut-studio.git
cd clearcut-studio
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows
pip install -e ".[dev]"
python scripts/fetch_ffmpeg.py
python -m clearcut
```

See **[docs/INSTALL.md](docs/INSTALL.md)** for full instructions, GPU setup,
and building signed installers for Windows and Linux.

See **[docs/USAGE.md](docs/USAGE.md)** for the full workflow.

See **[docs/LEGAL.md](docs/LEGAL.md)** for what is and isn't allowed.

---

## Screenshots

*(Placeholder — add real screenshots to `docs/images/` after first run.)*

---

## License

MIT — see [LICENSE](LICENSE).
