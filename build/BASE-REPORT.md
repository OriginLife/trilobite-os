# Trilobite OS 0.1 – base chroot report (worker: base)

Script: `build/02-chroot-packages.sh /path/to/chroot` (idempotent; re-run restores the full kernel module set, then trims again).
Chroot: debootstrap minbase trixie + this script. Live-boot tested in QEMU (TCG): reaches graphical.target, lightdm autologins "Trilobite Live" into XFCE.

## Sizes
| item | bytes |
|---|---|
| test squashfs (lead's exact mksquashfs cmd, /boot included) | 398,344,192 |
| vmlinuz-6.12.122+deb13-amd64 | 12,199,872 |
| initrd.img (xz, slimmed) | 16,911,780 |
| chroot on disk | ~1,300 MB |

ISO estimate (+20 MB grub, +15 MB theme): **~462 MB** as-is. The squashfs carries /boot (~29 MB, incompressible).
- Exclude `boot/initrd.img-*` from the squashfs (installer must run `update-initramfs -c -k all` anyway): ~446 MB.
- Also exclude `boot/vmlinuz-*` (installer copies /run/live/medium/live/vmlinuz to /boot): ~433 MB.

## Package choices / substitutions
- network-manager-gnome → `network-manager-applet` (the gnome name is transitional in trixie).
- polkit agent: `lxpolkit`. Left alone, apt picks ukui-polkit (Qt5 + OpenCV + GDAL, ~100 MB). **lxpolkit's autostart has NotShowIn=XFCE** → desktop worker: add `/etc/xdg/autostart/trilobite-polkit-agent.desktop` (Exec=lxpolkit, OnlyShowIn=XFCE;) or pkexec GUI prompts won't appear.
- Audio: `pipewire-pulse` + `wireplumber` (~23 MB smaller installed than pulseaudio), `alsa-ucm-conf`.
- Icon theme: **Adwaita + adwaita-icon-theme-legacy** (full-color). Adwaita is already a hard GTK dependency; legacy adds ~3 MB installed (7.6 MB on disk). elementary-xfce would add ~68 MB installed on top. Set xsettings Net/IconThemeName to `Adwaita` (the legacy icons are inherited fallbacks).
- `dbus-user-session` (no dbus-x11). `curl` (not wget; ~2 MB smaller overall).
- console-setup-minimal doesn't exist; console-setup skipped (+9.5 MB). keyboard-configuration only.
- Added (Recommends we'd otherwise lose): `user-setup` (live-config needs it to create the live user), `libpam-systemd`, `wpasupplicant` + `wireless-regdb` (NM Wi-Fi), `upower`, `xfce4-power-manager-plugins` (panel battery), `iproute2`, `tzdata`, `xdg-utils`, `xz-utils` (xz initramfs).
- Included: xserver-xorg-video-vesa (66 KB) + fbdev, xfce4-power-manager (+5 MB).
- Skipped: fastfetch (2 MB), screen locker (none installed), firmware (main only).
- Runtime tools for other workers are in: zenity, whiptail, libnotify-bin, parted, dosfstools, e2fsprogs, rsync, efibootmgr, grub-pc-bin, grub-efi-amd64-bin, grub2-common, curl, gpgv, sudo, pkexec.
- zenity 4 in trixie is GTK4 + libadwaita: ~19 MB raw / ~4 MB xz. yad (GTK3) would be cheaper but spec says zenity.

## Falkon / Qt WebEngine
libQt6WebEngineCore.so is 186 MB raw; Falkon + WebEngine set ≈ 211 MB raw, **~72 MB xz**. Trimmed: webenginedriver (18 MB, automation only), devtools .pak (9 MB → **F12/Inspect unavailable**), all non-en-US webengine locales, Qt .qm translations.

## python3 / perl / cpp (all hard dependencies, kept)
- python3.13 (~20 MB raw, ~4 MB xz): only xfce4-helpers needs it (Depends python3, python3-urllib3, for /usr/share/xfce4/xfce4-compose-mail) ← xfce4-settings ← xfce4-session. Can't be dropped without breaking apt.
- perl (~47 MB raw, ~7 MB xz): xfce4-terminal Depends perl:any (xfce4-terminal.wrapper).
- cpp-14 (~33 MB raw, ~10 MB xz): x11-xserver-utils (xrdb) ← xfce4-session; Debian's Xsession runs xrdb under set -e, so removing cc1 risks breaking login.

## Image config written by the script (ships in the image)
- /etc/apt/sources.list.d/debian.sources (trixie, trixie-updates, trixie-security; main). Build proxy file + CA copy (/etc/apt/build-ca.crt; /root isn't readable by _apt) and policy-rc.d are removed by an EXIT trap, also on failure. Verified gone.
- /etc/apt/apt.conf.d/01-trilobite-norecommends, /etc/dpkg/dpkg.cfg.d/01-trilobite-nodoc (docs except copyright, man, info, locales except en*, help except C, gtk-doc, lintian, qt .qm, webengine locales except en-US, webenginedriver, devtools pak, grub x86_64-efi/monolithic). These persist on installed systems (intended).
- hostname trilobite, /etc/hosts, en_US.UTF-8, Etc/UTC, empty /etc/machine-id.
- /etc/live/config.conf.d/trilobite.conf: LIVE_HOSTNAME=trilobite, LIVE_USERNAME=user, LIVE_USER_FULLNAME="Trilobite Live", groups audio cdrom dip floppy video render input plugdev netdev sudo users. Password is live-config's default "live". live-config components present: 0030-user-setup, 0040-sudo, 0050-locales, 0100-lightdm, 1170-xfce4-panel.
- initramfs: /etc/initramfs-tools/conf.d/trilobite.conf (MODULES=most, COMPRESS=xz) + hook /etc/initramfs-tools/hooks/zz-trilobite-slim (drops net/gpu/sound/media/wifi/bt drivers and udev hwdb.bin from the initrd, stores modules uncompressed so the outer xz packs them solidly). 42.5 MB → 16.9 MB.

## Kernel module trim (live image only)
/usr/lib/modules: 108 MB → 57 MB (modules are already .ko.xz, so this saves ~1:1 in the squashfs). The explicit list is `MODTRIM_TREES` in the script. Any trimmed module that a kept module depends on is put back automatically (modules.dep), and a sanity check fails the build if any of these is missing: virtio_blk/net/scsi/gpu, e1000, e1000e, r8169, ahci, ata_piix, sr_mod, isofs, squashfs, overlay, loop, vmwgfx, vboxvideo, vboxguest, bochs, qxl, i915, nouveau, radeon, uas, usb-storage, nvme, sdhci-pci, snd-hda-intel, snd-usb-audio, uvcvideo, ath9k, iwlwifi.
Removed: amdgpu (needs non-free firmware to modeset; AMD GCN+ falls back to simpledrm/vesa/fbdev) and xe; infiniband, isdn, staging, iio, comedi, mtd, target, accel, fpga, ntb, vdpa/vfio/vhost, nvdimm/cxl, ufs, can/fddi/wan/hamradio/arcnet/802154/dsa/wwan; datacenter NICs (mellanox, chelsio, qlogic, sfc, cavium, ice/i40e/ixgbe, bnxt ...); FC/RAID HBAs (qla2xxx, lpfc, megaraid, mpt3sas, smartpqi, aacraid ...); new or non-PC Wi-Fi (rtw89, ath11k/12k, wil6210, wcn36xx, ath6kl, mwifiex, ti, silabs, quantenna, hwsim); DVB/TV/radio/IR/capture media (webcam uvc/pwc kept); sound/soc, firewire/pcmcia/isa sound, soundwire; cluster/server filesystems and protocols (ocfs2, gfs2, dlm, ceph, afs, nfsd, bcachefs, sctp, tipc, rds, ...); usb gadget, usb atm.
Kept Wi-Fi modules (iwlwifi, rtlwifi, rtw88, brcm80211, mt76, rt2x00, ath10k) all need non-free firmware we don't ship: users add firmware-* themselves. ath9k/ath5k/rtl8187 work without firmware.

## Notes for lead / installer / desktop workers
1. Installed systems inherit the trimmed modules until the next Debian kernel update or `apt install --reinstall linux-image-$(uname -r)`.
2. Installer should run `dpkg --purge live-boot live-config live-config-systemd` (offline is fine), then `update-initramfs -c -k all`. Its call whether to keep zz-trilobite-slim on installed systems (harmless for disk boot, keeps the initrd small).
3. No wallpaper package is installed: the desktop is black until trilobite-theme/desktop land.
4. mksquashfs warns "Unrecognised xattr prefix system.posix_acl_*" (ACLs skipped). Harmless. Don't use -no-xattrs (it would drop file capabilities).
5. Every script run reinstalls the kernel package (needs network, +1 min) so the trim always starts from the full module set.
