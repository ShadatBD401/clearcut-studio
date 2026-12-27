#!/usr/bin/env bash
set -euo pipefail
# Build an AppImage from the PyInstaller dist/ folder.
# Requires linuxdeploy-x86_64.AppImage on PATH.

cd "$(dirname "$0")/.."
./scripts/build_linux.sh

APPDIR="AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
cp -r dist/ClearCutStudio/* "$APPDIR/usr/bin/"

cat > "$APPDIR/ClearCutStudio.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=ClearCut Studio
Exec=ClearCutStudio
Icon=clearcut
Categories=AudioVideo;Video;
EOF

cat > "$APPDIR/AppRun" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/ClearCutStudio" "$@"
EOF
chmod +x "$APPDIR/AppRun"

linuxdeploy-x86_64.AppImage --appdir "$APPDIR" --output appimage
echo "AppImage created."
