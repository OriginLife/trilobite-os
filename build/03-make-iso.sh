#!/bin/bash
# Trilobite OS - stage 3: squash the chroot and build a hybrid BIOS+UEFI live ISO (Debian live-boot layout).
# Usage: bash 03-make-iso.sh /path/to/chroot /path/to/staging-dir /path/to/output.iso
set -euxo pipefail
VER="$(sed -n 's/^VERSION_ID="\(.*\)"$/\1/p' "$1/usr/lib/os-release")"
C="$1"; S="$2"; OUT="$3"
KV="$(basename "$(ls -d "$C"/usr/lib/modules/* | sort -V | tail -1)")"
mkdir -p "$S/live" "$S/boot/grub/themes" "$S/.disk"
cp -L "$C/boot/vmlinuz-$KV" "$S/live/vmlinuz"
cp -L "$C/boot/initrd.img-$KV" "$S/live/initrd.img"
rm -rf "$S/boot/grub/themes/trilobite"
cp -a "$C/boot/grub/themes/trilobite" "$S/boot/grub/themes/"
chroot "$C" dpkg-query -W --showformat='${Package} ${Version}\n' > "$S/live/filesystem.packages"
echo "Trilobite OS $VER - amd64 ($(date -u +%Y%m%d))" > "$S/.disk/info"
rm -f "$S/live/filesystem.squashfs"
# kernel + initrd live next to the squashfs; the installer copies the kernel from the medium
# and builds a fresh initrd, so they are not stored twice.
mksquashfs "$C" "$S/live/filesystem.squashfs" -comp xz -Xbcj x86 -Xdict-size 100% -b 1M -noappend \
  -wildcards -e "proc/*" "sys/*" "dev/*" "run/*" "tmp/*" "boot/vmlinuz-*" "boot/initrd.img-*" \
  "var/cache/apt/*" "var/lib/apt/lists/*" "var/log/*" "root/.bash_history"
T=/boot/grub/themes/trilobite
cat > "$S/boot/grub/grub.cfg" <<G
insmod all_video
insmod gfxterm
insmod png
set gfxmode=1024x768,auto
set gfxpayload=keep
terminal_output gfxterm
loadfont $T/dejavu_sans_14.pf2
loadfont $T/dejavu_sans_16.pf2
loadfont $T/dejavu_sans_24.pf2
loadfont $T/dejavu_sans_bold_16.pf2
set theme=$T/theme.txt
set default=0
set timeout=10
menuentry "Start Trilobite OS" {
  linux /live/vmlinuz boot=live components quiet
  initrd /live/initrd.img
}
menuentry "Start Trilobite OS (safe graphics)" {
  linux /live/vmlinuz boot=live components nomodeset
  initrd /live/initrd.img
}
menuentry "Boot from first hard disk" {
  if [ "\$grub_platform" = "efi" ]; then exit; fi
  insmod chain
  insmod regexp
  # On BIOS the stick you booted from is (hd0), so the internal disk is (hd1). From a DVD it is (hd0).
  set disk=hd0
  if regexp '^hd0' "\$root"; then set disk=hd1; fi
  set root=\$disk
  chainloader +1
}
G
rm -f "$OUT"
grub-mkrescue -o "$OUT" "$S" -- -volid "TRILOBITE_${VER//./_}"
ls -la "$OUT"
(cd "$(dirname "$OUT")" && sha256sum "$(basename "$OUT")") > "$OUT.sha256"
