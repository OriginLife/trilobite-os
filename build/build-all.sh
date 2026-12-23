#!/bin/bash
# Trilobite OS - every stage in order, from nothing to the ISO.
# Usage (as root, on Debian/Ubuntu): bash build-all.sh WORK_DIR
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; W="${1:?usage: build-all.sh WORK_DIR}"; mkdir -p "$W"; W="$(realpath "$W")"
need=()
for t in debootstrap mksquashfs grub-mkrescue xorriso mformat dpkg-deb; do command -v "$t" >/dev/null || need+=("$t"); done
for f in /usr/lib/grub/i386-pc/moddep.lst /usr/lib/grub/x86_64-efi/moddep.lst /usr/share/keyrings/debian-archive-keyring.gpg; do
  [ -e "$f" ] || need+=("$f")
done
[ ${#need[@]} -eq 0 ] || { echo "missing: ${need[*]}" >&2
  echo "install: debootstrap debian-archive-keyring squashfs-tools xorriso mtools grub-common grub-pc-bin grub-efi-amd64-bin dpkg-dev" >&2; exit 1; }
[ ! -e "$W/chroot" ] || { echo "$W/chroot exists: remove it first (stage 2 can't re-run once our update source is in it)" >&2; exit 1; }
rm -rf "$W/debs" "$W/stage"; mkdir -p "$W/out"
bash "$H/01-base.sh" "$W/chroot"
bash "$H/02-chroot-packages.sh" "$W/chroot"
bash "$H/04-make-debs.sh" "$H/assets" "$W/debs"
bash "$H/02b-install-debs.sh" "$W/chroot" "$W/debs"
VER="$(sed -n 's/^VERSION_ID="\(.*\)"$/\1/p' "$H/assets/trilobite-branding/rootfs/usr/share/trilobite/release/os-release")"
bash "$H/03-make-iso.sh" "$W/chroot" "$W/stage" "$W/out/trilobite-os-$VER-amd64.iso"
