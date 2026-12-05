#!/usr/bin/env bash
# Builds dist/qubitz-x86_64.AppImage from a PyInstaller one-folder build (used by the release workflow).
# Usage: packaging/build_appimage.sh /path/to/appimagetool
set -euo pipefail
TOOL="${1:-appimagetool}"
cd "$(dirname "$0")/.."
pyinstaller --noconfirm --onedir --name qubitz --collect-data qubitz \
  --icon src/qubitz/assets/icon.png packaging/qubitz_entry.py
rm -rf AppDir
mkdir -p AppDir/usr/bin AppDir/usr/share/applications AppDir/usr/share/icons/hicolor/512x512/apps
cp -a dist/qubitz/. AppDir/usr/bin/
cp src/qubitz/assets/icon.png AppDir/qubitz.png
cp src/qubitz/assets/icon.png AppDir/usr/share/icons/hicolor/512x512/apps/qubitz.png
cat > AppDir/qubitz.desktop <<'DESK'
[Desktop Entry]
Type=Application
Name=qubitz
Comment=Learn how quantum computers work
Exec=qubitz
Icon=qubitz
Categories=Education;Science;Physics;
Terminal=false
DESK
cp AppDir/qubitz.desktop AppDir/usr/share/applications/
cat > AppDir/AppRun <<'RUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/qubitz" "$@"
RUN
chmod +x AppDir/AppRun
ARCH=x86_64 "$TOOL" --appimage-extract-and-run AppDir dist/qubitz-x86_64.AppImage
