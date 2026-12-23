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
# /etc and /var are up to date with /usr: without these stamps every live start rebuilds the library and hardware caches
touch "$C/etc/.updated" "$C/var/.updated"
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
# UEFI: Debian's signed boot chain (shim, then GRUB), so the ISO starts with Secure Boot on. It sits in a small
# FAT image for USB sticks and DVDs, and again as plain files for tools that copy the ISO's files to a stick.
SHIM="$C/usr/lib/shim"
ID="trilobite-$(date -u +%s)"
rm -rf "$S/EFI" "$S"/.disk/trilobite-* "$S/boot/grub/efi.img"
mkdir -p "$S/EFI/BOOT"
: > "$S/.disk/$ID"
cp "$SHIM/shimx64.efi.signed" "$S/EFI/BOOT/BOOTX64.EFI"
cp "$SHIM/mmx64.efi.signed" "$S/EFI/BOOT/mmx64.efi"
cp "$C/usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed" "$S/EFI/BOOT/grubx64.efi"
EFI="$(mktemp -d)"; trap 'rm -rf "$EFI"' EXIT
cat > "$EFI/grub.cfg" <<G
search --no-floppy --set=root --file /.disk/$ID
set prefix=(\$root)/boot/grub
configfile \$prefix/grub.cfg
G
truncate -s 8M "$EFI/efi.img"
mkfs.vfat -n TRILOEFI "$EFI/efi.img" >/dev/null
mmd -i "$EFI/efi.img" ::/EFI ::/EFI/BOOT ::/boot ::/boot/grub
mcopy -i "$EFI/efi.img" "$S"/EFI/BOOT/* ::/EFI/BOOT/
mcopy -i "$EFI/efi.img" "$EFI/grub.cfg" ::/boot/grub/grub.cfg
rm -f "$OUT"
# BIOS: a GRUB core image that boots from DVDs, and through its hybrid boot sector from USB sticks
B=/usr/lib/grub/i386-pc
rm -rf "$S/boot/grub/i386-pc"
mkdir -p "$S/boot/grub/i386-pc"
cp "$B"/*.mod "$B"/*.lst "$S/boot/grub/i386-pc/"
grub-mkimage -O i386-pc-eltorito -d "$B" -p /boot/grub -o "$S/boot/grub/i386-pc/eltorito.img" \
  biosdisk iso9660 part_msdos part_gpt normal search configfile
xorriso -as mkisofs -R -J -joliet-long -V "TRILOBITE_${VER//./_}" -o "$OUT" \
  --grub2-mbr "$B/boot_hybrid.img" -partition_offset 16 --mbr-force-bootable \
  -append_partition 2 0xef "$EFI/efi.img" -appended_part_as_gpt \
  -c /boot.catalog -b /boot/grub/i386-pc/eltorito.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot \
  "$S"
ls -la "$OUT"
(cd "$(dirname "$OUT")" && sha256sum "$(basename "$OUT")") > "$OUT.sha256"
