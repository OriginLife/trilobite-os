#!/bin/bash
# Rebuild every generated file of the trilobite-theme package.
# usage: bash src/build.sh [ROOTFS_DIR] [LIBGTK3_SO]
#   ROOTFS_DIR  default: <package>/rootfs (wiped and regenerated)
#   LIBGTK3_SO  libgtk-3.so.0 whose built-in Adwaita CSS gets recoloured
#               (best: the target Debian chroot's copy; default: the build host's)
# Needs: python3 + python3-pil + python3-numpy, librsvg2-bin (rsvg-convert), grub-common (grub-mkfont),
#        fonts-dejavu-core, libglib2.0-bin (gresource), libgtk-3-0.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PKG="$(dirname "$HERE")"
ROOT="${1:-$PKG/rootfs}"
LIBGTK="${2:-/usr/lib/x86_64-linux-gnu/libgtk-3.so.0}"
export PYTHONDONTWRITEBYTECODE=1
for t in python3 rsvg-convert grub-mkfont gresource; do
  command -v "$t" >/dev/null || { echo "missing tool: $t" >&2; exit 1; }
done
[ -f "$LIBGTK" ] || { echo "missing $LIBGTK" >&2; exit 1; }
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
rm -rf "$ROOT/usr/share/icons" "$ROOT/usr/share/pixmaps" "$ROOT/usr/share/backgrounds" \
       "$ROOT/usr/share/themes" "$ROOT/boot"
mkdir -p "$ROOT"
python3 "$HERE/icons.py" "$ROOT" "$WORK"
python3 "$HERE/wallpaper.py" "$ROOT" "$WORK"
python3 "$HERE/recolor_gtk3.py" "$LIBGTK" "$ROOT/usr/share/themes/Trilobite"
python3 "$HERE/xfwm4.py" "$ROOT/usr/share/themes/Trilobite"
python3 "$HERE/grub.py" "$ROOT" "$WORK"
python3 "$HERE/preview.py" "$ROOT" "$PKG/preview.png"
echo "rootfs: $(du -sk "$ROOT" | cut -f1) KB in $(find "$ROOT" -type f | wc -l) files"
