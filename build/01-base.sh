#!/bin/bash
# Trilobite OS - stage 1: minimal Debian trixie chroot.
# Usage: 01-base.sh /path/to/chroot [mirror]
set -euxo pipefail
C="$1"; M="${2:-https://deb.debian.org/debian}"
debootstrap --keyring=/usr/share/keyrings/debian-archive-keyring.gpg --arch=amd64 --variant=minbase --include=ca-certificates trixie "$C" "$M"
