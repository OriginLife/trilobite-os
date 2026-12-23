#!/bin/bash
# Rebuild the ISO from build/ without the Debian archive: unpack an existing Trilobite ISO,
# install freshly built trilobite-*.deb over it, and pack it again with the project's own scripts.
# Picks up changes in build/assets/ and 03-make-iso.sh. It does NOT run 01-base.sh or
# 02-chroot-packages.sh, so a change to the Debian package set needs build-all.sh instead.
# Usage (root): remaster.sh BASE.iso WORK_DIR   ->  WORK_DIR/out/trilobite-os-dev.iso
set -euo pipefail
B="$(cd "$(dirname "$0")/../../../build" && pwd)"
ISO="$(realpath "${1:?usage: remaster.sh BASE.iso WORK_DIR}")"; mkdir -p "${2:?usage: remaster.sh BASE.iso WORK_DIR}"; W="$(realpath "$2")"
for d in chroot live stage debs; do [ ! -e "$W/$d" ] || { echo "$W/$d exists: use an empty WORK_DIR" >&2; exit 1; }; done
mkdir -p "$W/out"
xorriso -osirrox on -indev "$ISO" -extract /live "$W/live" 2>/dev/null
unsquashfs -no-progress -d "$W/chroot" "$W/live/filesystem.squashfs" >/dev/null
# the squashfs ships without kernel and initrd (they sit next to it); 03-make-iso.sh wants them in /boot
KV="$(basename "$(ls -d "$W"/chroot/usr/lib/modules/* | sort -V | tail -1)")"
install -m644 "$W/live/vmlinuz" "$W/chroot/boot/vmlinuz-$KV"
install -m644 "$W/live/initrd.img" "$W/chroot/boot/initrd.img-$KV"
bash "$B/04-make-debs.sh" "$B/assets" "$W/debs"
bash "$B/02b-install-debs.sh" "$W/chroot" "$W/debs"
bash "$B/03-make-iso.sh" "$W/chroot" "$W/stage" "$W/out/trilobite-os-dev.iso"
