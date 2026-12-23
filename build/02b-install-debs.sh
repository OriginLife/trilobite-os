#!/bin/bash
# Trilobite OS - stage 2b: install the Trilobite packages into the chroot.
# Usage: bash 02b-install-debs.sh /path/to/chroot DEBS_DIR   (run after 02-chroot-packages.sh)
# Offline: every dependency is already in the chroot, so this fails if one is missing.
set -euo pipefail
C="$(realpath "${1:?chroot}")"; D="$(realpath "${2:?debs dir}")"
in_c() { LC_ALL=C DEBIAN_FRONTEND=noninteractive PATH=/usr/sbin:/usr/bin:/sbin:/bin chroot "$C" "$@"; }
cleanup() { rm -rf "$C/tmp/debs" "$C/usr/sbin/policy-rc.d"; umount "$C/dev" 2>/dev/null || true; umount "$C/proc" 2>/dev/null || true; }
trap cleanup EXIT
mount -t proc proc "$C/proc"; mount --bind /dev "$C/dev"
printf '#!/bin/sh\nexit 101\n' > "$C/usr/sbin/policy-rc.d"; chmod 755 "$C/usr/sbin/policy-rc.d"
mkdir -p "$C/tmp/debs"; cp "$D"/trilobite-*_all.deb "$C/tmp/debs/"
in_c sh -c 'dpkg -i /tmp/debs/*.deb'
in_c dpkg --audit
in_c sh -c 'dpkg-query -W -f="\${Package} \${Version} \${db:Status-Status}\n" "trilobite-*"'
rm -f "$C"/var/lib/dpkg/*-old; : > "$C/etc/machine-id"
find "$C/var/log" -type f -delete
