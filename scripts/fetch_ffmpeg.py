"""Download a static FFmpeg build for the current platform into resources/ffmpeg."""
from __future__ import annotations
import platform
import shutil
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

DEST = Path(__file__).resolve().parent.parent / "resources" / "ffmpeg"
DEST.mkdir(parents=True, exist_ok=True)

URLS = {
    ("Windows", "AMD64"): "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip",
    ("Linux", "x86_64"):  "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz",
    ("Linux", "aarch64"): "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-arm64-static.tar.xz",
}


def main() -> int:
    sysname = platform.system()
    arch = platform.machine()
    url = URLS.get((sysname, arch))
    if not url:
        print(f"No prebuilt FFmpeg for {sysname} {arch}. Install FFmpeg via your "
              f"package manager and ensure it is on PATH.")
        return 1
    tmp = DEST / "download.tmp"
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, tmp)
    extract_dir = DEST / "_extract"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir()
    if url.endswith(".zip"):
        with zipfile.ZipFile(tmp) as z:
            z.extractall(extract_dir)
        targets = ("ffmpeg.exe", "ffprobe.exe")
    else:
        with tarfile.open(tmp) as t:
            t.extractall(extract_dir)
        targets = ("ffmpeg", "ffprobe")
    for name in targets:
        src = next(extract_dir.rglob(name), None)
        if src is None:
            print(f"Could not find {name} in archive", file=sys.stderr)
            return 1
        dst = DEST / name
        shutil.copy2(src, dst)
        if sysname != "Windows":
            dst.chmod(0o755)
    tmp.unlink(missing_ok=True)
    shutil.rmtree(extract_dir, ignore_errors=True)
    print(f"FFmpeg ready in {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
