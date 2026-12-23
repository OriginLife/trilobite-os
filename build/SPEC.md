# Trilobite OS 0.1 build spec (shared by all workers)

Second distro by OriginLife. Evolution/fossil theme. Separate from Atrium OS.
All art must be ORIGINAL (drawn in code). Nothing from Spore or any other trademarked work.

## Product
- Base: Debian 13 "trixie" amd64 + XFCE 4.20. Public release, light enough for old machines. No Steam, not for gaming.
- Hard target: final ISO <= 500 MB (500,000,000 bytes, aim ~470 MB). Every MB counts: no docs, no recommends, no python if avoidable.
- Apps: Falkon (browser), Thunar (files), Mousepad (text), Ristretto (images), Audacious (music), xfce4-terminal.
- Display manager: lightdm + lightdm-gtk-greeter. Live user autologin via live-config (user "user", password "live").
- Live ISO via Debian live-boot (kernel cmdline `boot=live components`), squashfs at /live/filesystem.squashfs.
  At runtime the read-only squashfs is mounted at /run/live/rootfs/filesystem.squashfs (pristine copy, no live user).
- Hybrid BIOS + UEFI ISO built with grub-mkrescue.
- Installer: simple text UI (whiptail), command `trilobite-install`, plus an unattended mode for testing.
- Updates: one click from GitHub Pages apt repo https://originlife.github.io/trilobite-apt/ (suite `stable`, component `main`,
  Origin/Label "Trilobite OS"), signed. Debian's own updates come from deb.debian.org (trixie, trixie-updates, trixie-security).
- No python3 in the image unless unavoidable (shell + whiptail + zenity only).

## Look
- XFCE bottom panel. Bottom-left: Whisker menu button whose icon is an original trilobite (icon name `trilobite-menu`).
- Palette (use these exact names/hex everywhere):
  - bone        #EFE6D2  window/background base
  - sandstone   #D8C29D  panel, headerbars, titlebars
  - sand-deep   #B89B72  borders, inactive, scrollbars
  - slate       #2F3A40  main text
  - slate-dark  #1F272B  dark text / terminal bg
  - nacre       #6E97A6  accent / selection (white text on it)
  - nacre-light #A9C7CF  hover / highlights
  - nacre-pink  #C9B3C6  iridescent secondary shimmer
- Wallpaper: rock strata (sandstone layers) with embedded fossils (trilobites, ammonites, crinoids, shells), and a Cambrian sea
  at the top (water, light rays, anomalocaris-like silhouettes, sponges). Original, drawn in code.
- Fonts: fonts-dejavu-core only (size).

## Packages (all `Architecture: all`, version 0.1.0, Maintainer "Trilobite OS <noreply@users.noreply.github.com>")
Each package's source lives in /mnt/project-files/trilobite-os/build/assets/<package>/ :
  rootfs/      files installed as-is (owned by root)
  control      extra control fields only (Depends:, Recommends:, Description:, Conflicts: ...). No Package/Version/Arch lines.
  postinst / prerm / postrm / preinst   optional maintainer scripts (#!/bin/sh, set -e, idempotent)
  conffiles    optional
Owners:
- trilobite-theme      (worker: theme/art)      GTK3 + xfwm4 theme "Trilobite", icons, wallpapers, GRUB theme, lightdm background
- trilobite-desktop    (worker: desktop config) xfconf system defaults, panel, greeter config, default apps, terminal colors
- trilobite-installer  (worker: installer)      /usr/sbin/trilobite-install, desktop launcher (live only), live-config bits
- trilobite-branding   (worker: updates)        os-release/lsb-release/issue diversions, apt source + keyring, kernel->update-grub hook
- trilobite-updater    (worker: updates)        one-click updater (zenity), polkit rule, daily check + notification
Build scripts (/mnt/project-files/trilobite-os/build/): 01-base.sh 02-chroot-packages.sh 03-make-iso.sh (lead),
04-make-debs.sh 05-publish-apt-repo.sh (updates worker), test/ (test worker).

## Fixed paths
- Menu icon:   /usr/share/icons/hicolor/scalable/apps/trilobite-menu.svg (+ PNG 16 22 24 32 48 64 128 256 in hicolor/NxN/apps/)
- Logo:        /usr/share/icons/hicolor/scalable/apps/trilobite-logo.svg (+ same PNG sizes)
- GTK/xfwm4:   /usr/share/themes/Trilobite/{gtk-3.0,xfwm4}/
- Wallpapers:  /usr/share/backgrounds/trilobite/cambrian-strata-{1366x768,1920x1080,2560x1440}.png  and default.png (1920 copy or symlink)
- Greeter bg:  /usr/share/backgrounds/trilobite/login.png
- GRUB theme:  /boot/grub/themes/trilobite/theme.txt (+ background.png, .pf2 fonts). Live ISO menu title "Trilobite OS".
- Icon theme:  base icon theme decided by lead after size check (default assume `elementary-xfce` or `Adwaita`); set via xsettings.

## Host
Ubuntu 24.04 build container, root, 4 CPUs, no KVM (QEMU TCG only, slow). Needs access to deb.debian.org and security.debian.org.

## Added Dec 22 (icons + Wi-Fi)
- New package `trilobite-icons`: icon theme "Trilobite" (falls back to Adwaita). `trilobite-desktop` 0.1.1 turns it on for the desktop and the login screen.
  The start button keeps `trilobite-menu` from `trilobite-theme`. Source art: `assets/trilobite-icons/src` (node draw.js, then python3 build.py).
- Wi-Fi firmware: Broadcom and MediaTek/Ralink added to Intel, Realtek and Atheros. ISO is about 523 MB.
- `trilobite-updater` 0.1.1: Debian updates still work when the Trilobite repo can't be reached.
- `02b-install-debs.sh` (installs our packages in the chroot) and `build-all.sh` (every stage in order).

## 0.1.1 (Dec 23)
- New packages: `trilobite-store` (yad app store, catalog in the package) and `trilobite-tuning` (zram swap). See CHANGES.md.
- OS version lives in `assets/trilobite-branding/rootfs/usr/share/trilobite/release/os-release`; the ISO name, volume id and
  installer title read it. Also bump `/etc/lsb-release` and `issue*` there, plus each changed package's `version` file.
