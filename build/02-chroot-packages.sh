#!/bin/bash
# Trilobite OS - stage 2: turn the minbase trixie chroot into the live base.
# Usage: bash 02-chroot-packages.sh /path/to/chroot
# Idempotent: safe to re-run on the same chroot.
# Needs: root, HTTPS_PROXY (optional) and /root/.ccr/ca-bundle.crt (optional) for the build proxy.
# Env knobs: TB_SKIP_MODTRIM=1 keeps the full kernel module tree.
set -euo pipefail

C="${1:?usage: $0 /path/to/chroot}"
C="$(realpath "$C")"
[ -x "$C/usr/bin/apt-get" ] || { echo "not a Debian chroot: $C" >&2; exit 1; }
[ "$(id -u)" = 0 ] || { echo "run as root" >&2; exit 1; }

CA_SRC="${TB_CA_BUNDLE:-/root/.ccr/ca-bundle.crt}"
PROXY="${HTTPS_PROXY:-${https_proxy:-}}"
# The CA copy must be readable by apt's sandbox user (_apt), so not under /root.
CA_IN_CHROOT=/etc/apt/build-ca.crt

log() { printf '\n=== [%s] %s\n' "$(date +%T)" "$*"; }
in_c() {
    LC_ALL=C LANG=C DEBIAN_FRONTEND=noninteractive DEBCONF_NONINTERACTIVE_SEEN=true \
        PATH=/usr/sbin:/usr/bin:/sbin:/bin chroot "$C" "$@"
}
apt_c() { in_c apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold "$@"; }

# ---------------------------------------------------------------- mounts / cleanup
MOUNTED=()
mount_c() {
    local what="$1" where="$C/$2"; shift 2
    mkdir -p "$where"
    if ! mountpoint -q "$where"; then
        mount "$@" "$what" "$where"
        MOUNTED+=("$where")
    fi
}
cleanup() {
    local rc=$?
    set +e
    rm -f "$C/etc/apt/apt.conf.d/99build-proxy" "$C$CA_IN_CHROOT" "$C/root/build-ca.crt"
    rm -f "$C/usr/sbin/policy-rc.d"
    # unmount in reverse order (lazy as a last resort)
    local i
    for (( i=${#MOUNTED[@]}-1; i>=0; i-- )); do
        umount "${MOUNTED[$i]}" 2>/dev/null || umount -l "${MOUNTED[$i]}"
    done
    if [ $rc -ne 0 ]; then echo "02-chroot-packages.sh FAILED (rc=$rc)" >&2; fi
    exit $rc
}
trap cleanup EXIT INT TERM

mount_c proc proc -t proc
mount_c sysfs sys -t sysfs
mount_c devtmpfs dev -t devtmpfs 2>/dev/null || mount_c /dev dev --bind
mount_c devpts dev/pts -t devpts -o gid=5,mode=620,ptmxmode=666,newinstance
mount_c tmpfs run -t tmpfs -o mode=755

# No services may start inside the chroot.
printf '#!/bin/sh\nexit 101\n' > "$C/usr/sbin/policy-rc.d"
chmod 755 "$C/usr/sbin/policy-rc.d"

# ---------------------------------------------------------------- apt + dpkg config
log "apt sources, proxy, dpkg excludes"
rm -f "$C/etc/apt/sources.list"
mkdir -p "$C/etc/apt/sources.list.d" "$C/etc/apt/apt.conf.d" "$C/etc/dpkg/dpkg.cfg.d"
cat > "$C/etc/apt/sources.list.d/debian.sources" <<'EOF'
Types: deb
URIs: https://deb.debian.org/debian
Suites: trixie trixie-updates
Components: main non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: https://security.debian.org/debian-security
Suites: trixie-security
Components: main non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
EOF

if [ -n "$PROXY" ]; then
    {
        echo "Acquire::https::Proxy \"$PROXY\";"
        if [ -r "$CA_SRC" ]; then
            install -m 644 "$CA_SRC" "$C$CA_IN_CHROOT"
            echo "Acquire::https::CaInfo \"$CA_IN_CHROOT\";"
        fi
    } > "$C/etc/apt/apt.conf.d/99build-proxy"
fi

cat > "$C/etc/apt/apt.conf.d/01-trilobite-norecommends" <<'EOF'
// Trilobite OS: keep the system small.
APT::Install-Recommends "false";
APT::Install-Suggests "false";
EOF

cat > "$C/etc/dpkg/dpkg.cfg.d/01-trilobite-nodoc" <<'EOF'
# Trilobite OS: do not install docs, manuals or foreign translations.
path-exclude=/usr/share/doc/*
path-include=/usr/share/doc/*/copyright
path-exclude=/usr/share/man/*
path-exclude=/usr/share/info/*
path-exclude=/usr/share/gtk-doc/*
path-exclude=/usr/share/lintian/*
path-exclude=/usr/share/linda/*
path-exclude=/usr/share/locale/*
path-include=/usr/share/locale/en*
path-include=/usr/share/locale/locale.alias
path-exclude=/usr/share/help/*
path-include=/usr/share/help/C/*
path-exclude=/usr/share/omf/*
path-exclude=/usr/share/qt6/translations/*.qm
path-exclude=/usr/share/qt6/translations/qtwebengine_locales/*
path-include=/usr/share/qt6/translations/qtwebengine_locales/en-US.pak
path-exclude=/usr/share/qt5/translations/*.qm
# ChromeDriver-style automation helper, not used by Falkon
path-exclude=/usr/lib/qt6/libexec/webenginedriver
# Falkon developer tools (F12 / Inspect) resources; the browser runs without them
path-exclude=/usr/share/qt6/resources/qtwebengine_devtools_resources.pak
# prebuilt EFI images only used to build grub-efi-amd64-signed; grub-install builds its own
path-exclude=/usr/lib/grub/x86_64-efi/monolithic/*
EOF

# ---------------------------------------------------------------- base system settings
log "hostname, hosts, timezone, locale preseed"
echo trilobite > "$C/etc/hostname"
cat > "$C/etc/hosts" <<'EOF'
127.0.0.1	localhost
127.0.1.1	trilobite

::1		localhost ip6-localhost ip6-loopback
ff02::1		ip6-allnodes
ff02::2		ip6-allrouters
EOF

in_c debconf-set-selections <<'EOF'
locales	locales/locales_to_be_generated	multiselect	en_US.UTF-8 UTF-8
locales	locales/default_environment_locale	select	en_US.UTF-8
tzdata	tzdata/Areas	select	Etc
tzdata	tzdata/Zones/Etc	select	UTC
keyboard-configuration	keyboard-configuration/layoutcode	string	us
keyboard-configuration	keyboard-configuration/modelcode	string	pc105
keyboard-configuration	keyboard-configuration/xkb-keymap	select	us
EOF
ln -sfn /usr/share/zoneinfo/Etc/UTC "$C/etc/localtime"
echo "Etc/UTC" > "$C/etc/timezone"

# initramfs: live needs most modules; xz keeps the initrd small. Set before the kernel arrives.
mkdir -p "$C/etc/initramfs-tools/conf.d"
cat > "$C/etc/initramfs-tools/conf.d/trilobite.conf" <<'EOF'
MODULES=most
COMPRESS=xz
EOF

# ---------------------------------------------------------------- packages
PKGS=(
    # kernel, live, init
    linux-image-amd64 initramfs-tools live-boot live-config live-config-systemd user-setup
    systemd-sysv libpam-systemd dbus-user-session sudo locales tzdata keyboard-configuration iproute2
    # X + login
    xserver-xorg-core xserver-xorg-input-libinput xserver-xorg-video-fbdev xserver-xorg-video-vesa
    lightdm lightdm-gtk-greeter
    # XFCE
    xfce4-session xfwm4 xfdesktop4 xfce4-panel xfce4-settings xfconf xfce4-terminal
    xfce4-whiskermenu-plugin xfce4-notifyd xfce4-power-manager xfce4-power-manager-plugins upower xfce4-pulseaudio-plugin
    # apps (spec)
    thunar mousepad ristretto audacious falkon
    # trash, USB drives and discs in the file manager and on the desktop
    gvfs thunar-volman
    # clock sync
    systemd-timesyncd
    # Cal's tour (trilobite-tutorial)
    python3 python3-gi python3-gi-cairo gir1.2-gtk-3.0
    # network
    network-manager network-manager-applet wpasupplicant wireless-regdb
    # audio; the SOF firmware drives the sound chips in newer Intel and AMD laptops
    pipewire-pulse wireplumber alsa-ucm-conf firmware-sof-signed
    # Bluetooth, with sound over it
    blueman bluez libspa-0.2-bluetooth
    # screen lock
    xfce4-screensaver
    # polkit + an auth agent (GTK, small; avoids apt picking a Qt/ukui one)
    polkitd pkexec lxpolkit
    # tools other workers need at runtime (installer / updater)
    yad whiptail libnotify-bin parted dosfstools e2fsprogs rsync efibootmgr
    grub-pc-bin grub-efi-amd64-bin grub2-common
    # Secure Boot: Microsoft-signed shim and Debian-signed GRUB, for the ISO and for installed systems
    shim-signed grub-efi-amd64-signed
    # misc
    # firmware: AMD + Intel graphics, and Wi-Fi out of the box
    # (Intel, Realtek, Atheros/Qualcomm, Broadcom, MediaTek/Ralink)
    firmware-amd-graphics firmware-intel-graphics firmware-iwlwifi firmware-realtek firmware-atheros
    firmware-brcm80211 firmware-mediatek
    librsvg2-common fonts-dejavu-core adwaita-icon-theme adwaita-icon-theme-legacy xdg-user-dirs xdg-utils
    ca-certificates curl gpgv less nano xz-utils
)

log "apt-get update"
apt_c update
log "upgrade + install ${#PKGS[@]} packages"
apt_c --no-install-recommends dist-upgrade
apt_c --no-install-recommends install "${PKGS[@]}"
# drop anything no longer needed (e.g. left over from earlier runs)
apt_c purge zenity zenity-common 2>/dev/null || true
apt_c --purge autoremove
# rare Wi-Fi firmware (chips whose drivers the live image drops anyway)
for f in ath12k ath6k wil6210.fw wil6210.brd wil6436.fw wil6436.brd qca/QCA2066 ath10k/WCN3990 ath11k/WCN6750 ath11k/IPQ5018 ath11k/IPQ6018 ath11k/IPQ8074 ath11k/QCN9074 amdnpu intel/vsc intel/ipu amdgpu/aldebaran_* amdgpu/arcturus_* amdgpu/gc_9_4_3_* amdgpu/gc_9_4_4_* amdgpu/*_13_0_6* amdgpu/*_13_0_14* amdgpu/*_4_0_3* amdgpu/sdma_4_4_*; do
    rm -rf "$C"/usr/lib/firmware/$f  # unquoted on purpose: globs
done
# MediaTek: router, phone and Chromebook-SoC blobs; PC Wi-Fi (mt76xx, mt7921/22/25) stays
for f in mt7996 mt7988 mt8173 mt8183 mt8186 mt8188 mt8192 mt8195 sof sof-tplg 'mt7915*' 'mt7916*' 'mt7981*' 'mt7986*' 'mt7988*' 'mt7622*'; do
    rm -rf "$C"/usr/lib/firmware/mediatek/$f  # unquoted on purpose: globs
done
# links left dangling by the lines above (inside the chroot: regulatory.db is an absolute /etc/alternatives link)
in_c find /usr/lib/firmware/mediatek -xtype l -delete
in_c test -s /usr/lib/firmware/regulatory.db

# iwlwifi loads only the newest API version it supports for each chip, so older copies of the same
# firmware are never read. Drop those; keep the newest usable one and anything newer.
prune_iwlwifi() {
    local kv; kv="$(basename "$(ls -d "$C"/usr/lib/modules/* | sort -V | tail -1)")"
    find "$C/usr/lib/modules/$kv" -name 'iwl*.ko*' -printf '/usr/lib/modules/%P\n' | sed "s#^/usr/lib/modules/#&$kv/#" \
        | while read -r m; do in_c modinfo -F firmware "$m"; done | sort -u > "$C/tmp/iwl.want"
    [ -s "$C/tmp/iwl.want" ] || { echo "E: iwlwifi lists no firmware" >&2; return 1; }
    find "$C/usr/lib/firmware" -maxdepth 1 -name 'iwlwifi-*.ucode' -printf '%f\n' > "$C/tmp/iwl.have"
    # names are <chip>-<api>.ucode
    awk '{ api = $0; sub(/\.ucode$/, "", api); chip = api; sub(/-[0-9]+$/, "", chip); sub(/^.*-/, "", api); api += 0 }
         NR == FNR { if (api > max[chip]) max[chip] = api; next }
         { have[$0] = chip; ver[$0] = api
           if ((chip in max) && api <= max[chip] && api > best[chip]) best[chip] = api }
         END { for (f in have) if ((have[f] in best) && ver[f] < best[have[f]]) print f }' \
        "$C/tmp/iwl.want" "$C/tmp/iwl.have" | sort > "$C/tmp/iwl.rm"
    echo "   removing $(wc -l < "$C/tmp/iwl.rm") superseded iwlwifi files"
    (cd "$C/usr/lib/firmware" && xargs -r rm -f < "$C/tmp/iwl.rm")
    rm -f "$C/tmp/iwl.want" "$C/tmp/iwl.have" "$C/tmp/iwl.rm"
}
prune_iwlwifi
# camera processor firmware; Debian's amdgpu is built without that driver
rm -f "$C"/usr/lib/firmware/amdgpu/isp_4_1_1.bin

# locale
sed -i 's/^# *en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' "$C/etc/locale.gen"
in_c locale-gen
printf 'LANG=en_US.UTF-8\n' > "$C/etc/default/locale"

# ---------------------------------------------------------------- live-config
log "live-config defaults"
mkdir -p "$C/etc/live/config.conf.d"
cat > "$C/etc/live/config.conf.d/trilobite.conf" <<'EOF'
# Trilobite OS live session defaults (read by live-config at boot)
LIVE_HOSTNAME="trilobite"
LIVE_USERNAME="user"
LIVE_USER_FULLNAME="Trilobite Live"
LIVE_USER_DEFAULT_GROUPS="audio cdrom dip floppy video render input plugdev netdev sudo users"
LIVE_LOCALES="en_US.UTF-8"
LIVE_TIMEZONE="Etc/UTC"
EOF
# (user-setup skips groups that don't exist)

# ---------------------------------------------------------------- kernel module trim
# Only the live image is trimmed. On an installed system the next Debian kernel package
# (or `apt install --reinstall linux-image-$(uname -r)`) brings the full module set back.
# Kept on purpose: virtio*, e1000/e1000e/igb, r8169, ahci/ata_piix/libata, nvme, usb-storage/uas,
# mmc, sr_mod/isofs/udf, squashfs/overlay/loop, vboxguest/vboxsf/vboxvideo/vmwgfx, bochs/cirrus/qxl,
# virtio-gpu, i915, nouveau, radeon, gma500, simpledrm, HDA audio, SOF audio, USB audio, uvcvideo,
# ath9k/ath5k/ath10k, rtl818x/rtlwifi/rtw88, iwlwifi/iwlegacy, b43/brcm80211, mt76, rt2x00
# (their firmware ships too, see PKGS).
MODTRIM_TREES=(
    # GPU: amdgpu + xe kept (their firmware ships)
    # datacenter / exotic
    drivers/infiniband drivers/isdn drivers/staging drivers/iio drivers/comedi drivers/mtd
    drivers/target drivers/nvme/target drivers/accel drivers/fpga drivers/hwtracing drivers/ntb
    drivers/vdpa drivers/vfio drivers/vhost drivers/nvdimm drivers/cxl drivers/dax drivers/ufs drivers/edac
    drivers/counter drivers/most drivers/greybus drivers/fieldbus drivers/siox drivers/slimbus
    drivers/w1 drivers/ipack drivers/atm drivers/android drivers/gnss drivers/tee drivers/nfc
    drivers/misc/habanalabs drivers/crypto/intel/qat drivers/crypto/cavium drivers/crypto/marvell
    drivers/scsi/qla2xxx drivers/scsi/qla4xxx drivers/scsi/lpfc drivers/scsi/bfa drivers/scsi/be2iscsi
    drivers/scsi/bnx2fc drivers/scsi/bnx2i drivers/scsi/csiostor drivers/scsi/cxgbi drivers/scsi/fnic
    drivers/scsi/qedf drivers/scsi/qedi drivers/scsi/mpi3mr drivers/scsi/mpt3sas drivers/scsi/megaraid
    drivers/scsi/smartpqi drivers/scsi/aacraid drivers/scsi/aic7xxx drivers/scsi/aic94xx drivers/scsi/pm8001
    drivers/scsi/isci drivers/scsi/fcoe drivers/scsi/libfc drivers/scsi/esas2r drivers/scsi/arcmsr
    drivers/scsi/mvsas drivers/scsi/snic drivers/scsi/elx drivers/scsi/hisi_sas drivers/scsi/libsas
    drivers/net/can drivers/net/fddi drivers/net/wan drivers/net/hamradio drivers/net/arcnet
    drivers/net/ieee802154 drivers/net/dsa drivers/net/wwan
    drivers/net/ethernet/mellanox drivers/net/ethernet/chelsio drivers/net/ethernet/qlogic
    drivers/net/ethernet/sfc drivers/net/ethernet/cavium drivers/net/ethernet/huawei
    drivers/net/ethernet/emulex drivers/net/ethernet/netronome drivers/net/ethernet/pensando
    drivers/net/ethernet/microsoft drivers/net/ethernet/fungible drivers/net/ethernet/brocade
    drivers/net/ethernet/cisco drivers/net/ethernet/wangxun drivers/net/ethernet/amazon
    drivers/net/ethernet/google drivers/net/ethernet/stmicro drivers/net/ethernet/marvell/octeontx2
    drivers/net/ethernet/marvell/prestera drivers/net/ethernet/intel/ice drivers/net/ethernet/intel/i40e
    drivers/net/ethernet/intel/idpf drivers/net/ethernet/intel/iavf drivers/net/ethernet/intel/ixgbe
    drivers/net/ethernet/intel/ixgbevf drivers/net/ethernet/broadcom/bnxt
    # Wi-Fi: new chips (unlikely on old PCs) and non-PC parts
    drivers/net/wireless/ath/ath12k
    drivers/net/wireless/ath/wil6210 drivers/net/wireless/ath/wcn36xx drivers/net/wireless/ath/ath6kl
    drivers/net/wireless/marvell/mwifiex drivers/net/wireless/ti drivers/net/wireless/silabs
    drivers/net/wireless/quantenna drivers/net/wireless/virtual
    # media: TV/DVB/radio/IR/capture; keep v4l2-core, mc, usb/uvc and pwc webcams
    drivers/media/dvb-frontends drivers/media/dvb-core drivers/media/pci drivers/media/tuners
    drivers/media/radio drivers/media/rc drivers/media/platform drivers/media/i2c drivers/media/spi
    drivers/media/test-drivers drivers/media/firewire drivers/media/mmc drivers/media/common
    drivers/media/usb/gspca drivers/media/usb/dvb-usb drivers/media/usb/dvb-usb-v2 drivers/media/usb/em28xx
    drivers/media/usb/cx231xx drivers/media/usb/pvrusb2 drivers/media/usb/au0828 drivers/media/usb/s2255
    drivers/media/usb/hdpvr drivers/media/usb/usbtv drivers/media/usb/ttusb-dec drivers/media/usb/ttusb-budget
    drivers/media/usb/stk1160 drivers/media/usb/hackrf drivers/media/usb/msi2500 drivers/media/usb/airspy
    drivers/media/usb/siano drivers/media/usb/as102 drivers/media/usb/b2c2 drivers/media/usb/go7007
    drivers/media/usb/dvb-usb drivers/media/usb/cx231xx drivers/media/usb/zr364xx drivers/media/usb/tm6000
    # sound: firewire/pcmcia/isa cards. sound/soc and drivers/soundwire stay: newer laptops need them
    sound/firewire sound/pcmcia sound/isa
    # filesystems / net protocols for clusters and servers
    fs/ocfs2 fs/gfs2 fs/dlm fs/ceph fs/orangefs fs/coda fs/afs fs/ubifs fs/jffs2 fs/nfsd fs/bcachefs
    fs/zonefs fs/omfs fs/qnx4 fs/qnx6 fs/efs fs/befs fs/bfs fs/sysv fs/freevxfs fs/adfs fs/affs fs/hpfs
    net/ceph net/rxrpc net/tipc net/rds net/sctp net/dccp net/batman-adv net/6lowpan net/ieee802154
    net/mac802154 net/nfc net/can net/atm net/appletalk net/x25 net/lapb net/phonet net/smc net/openvswitch
    # leaf modules that would otherwise pin the trees above
    drivers/crypto/chelsio net/sunrpc/xprtrdma drivers/usb/gadget drivers/usb/atm drivers/block/rbd.ko.xz
    drivers/xen/xen-scsiback.ko.xz drivers/md/md-cluster.ko.xz drivers/acpi/nfit drivers/virtio/virtio_vdpa.ko.xz
    fs/romfs drivers/net/usb/cdc-phonet.ko.xz net/bluetooth/bluetooth_6lowpan.ko.xz
    drivers/power/supply/bq27xxx_battery_hdq.ko.xz drivers/power/supply/ds2760_battery.ko.xz
    drivers/gpu/drm/i915/kvmgt.ko.xz
)
trim_modules() {
    local kv m t missing=0 kpkg
    # Start from the pristine module set so re-runs (and list changes) are deterministic.
    for kpkg in $(in_c dpkg-query -W -f '${db:Status-Abbrev} ${Package}\n' 'linux-image-[0-9]*' 2>/dev/null \
                  | awk '$1 == "ii" { print $2 }'); do
        if in_c dpkg --verify "$kpkg" 2>/dev/null | grep '/usr/lib/modules/' >/dev/null; then
            log "restoring full module set of $kpkg"
            apt_c --no-install-recommends install --reinstall "$kpkg"
        fi
    done
    for kv in "$C"/usr/lib/modules/*; do
        m="$kv/kernel"
        [ -d "$m" ] || continue
        log "module trim in $kv (before: $(du -sm "$kv" | cut -f1) MB)"
        # candidates = every module under the listed trees; then keep any candidate that a
        # surviving module depends on (modules.dep lists the full dependency closure).
        (
            cd "$kv"
            for t in "${MODTRIM_TREES[@]}"; do
                if [ -e "kernel/$t" ]; then find "kernel/$t" -type f; fi
            done
        ) | sort -u > "$C/tmp/modtrim.cand"
        awk -F': *' 'NR == FNR { cand[$0] = 1; next }
                     { mod[$1] = $2 }
                     END {
                        for (m in mod) if (!(m in cand)) {
                            n = split(mod[m], d, " ")
                            for (i = 1; i <= n; i++) if (d[i] in cand) { delete cand[d[i]]; kept[d[i]] = m }
                        }
                        for (k in kept) print "   kept (needed by " kept[k] "): " k > "/dev/stderr"
                        for (c in cand) print c
                     }' "$C/tmp/modtrim.cand" "$kv/modules.dep" > "$C/tmp/modtrim.rm"
        (cd "$kv" && xargs -r rm -f < "$C/tmp/modtrim.rm")
        find "$m" -depth -type d -empty -delete
        echo "   removed $(wc -l < "$C/tmp/modtrim.rm") modules"
        rm -f "$C/tmp/modtrim.cand" "$C/tmp/modtrim.rm"
        in_c depmod -a "$(basename "$kv")"
        log "module trim done (after: $(du -sm "$kv" | cut -f1) MB)"
    done
    # sanity: modules a VM / old PC must still have
    for t in virtio_blk virtio_net virtio_scsi virtio_gpu e1000 e1000e r8169 ahci ata_piix sr_mod isofs \
             squashfs overlay loop vmwgfx vboxvideo vboxguest bochs qxl i915 nouveau radeon uas usb-storage \
             nvme sdhci-pci snd-hda-intel snd-usb-audio snd-sof-pci-intel-tgl snd-sof-amd-rembrandt snd-soc-sof-sdw btusb uvcvideo ath9k iwlwifi amdgpu xe rtw89_8852be ath11k_pci rtw88_8822ce \
             brcmfmac brcmsmac b43 mt7921e mt7925e mt76x2e mt76x0e mt7601u rt2800pci rt2800usb rtl8192ce rtl8xxxu; do
        if ! in_c modinfo -k "$(basename "$(ls -d "$C"/usr/lib/modules/* | tail -1)")" "$t" >/dev/null 2>&1; then
            echo "W: module $t missing after trim" >&2; missing=1
        fi
    done
    [ $missing = 0 ] || { echo "E: required modules missing" >&2; return 1; }
}
if [ "${TB_SKIP_MODTRIM:-0}" != 1 ]; then trim_modules; fi

# initramfs slimming hook: the live initrd only has to find the boot medium and mount squashfs.
# Network, GPU, sound, media, Wi-Fi and Bluetooth drivers load later from the squashfs.
# Modules are also stored uncompressed in the initrd so the outer xz compresses them solidly.
mkdir -p "$C/etc/initramfs-tools/hooks"
cat > "$C/etc/initramfs-tools/hooks/zz-trilobite-slim" <<'EOF'
#!/bin/sh
# Trilobite OS: keep the live initramfs small. Runs after all other hooks.
# The live initrd only has to find the boot medium and mount the squashfs; network, GPU,
# sound, media, Wi-Fi and Bluetooth drivers load later from the root filesystem.
PREREQ=""
prereqs() { echo "$PREREQ"; }
case "$1" in prereqs) prereqs; exit 0 ;; esac
. /usr/share/initramfs-tools/hook-functions
# copy what earlier hooks queued now, so the cleanup below also covers it
apply_add_modules || exit 1
K="${DESTDIR}/usr/lib/modules/${version}/kernel"
[ -d "$K" ] || exit 0
for d in drivers/net drivers/gpu drivers/media drivers/infiniband drivers/bluetooth drivers/hwmon \
         drivers/iio drivers/watchdog drivers/isdn drivers/staging drivers/nfc sound \
         net/wireless net/mac80211 net/bluetooth; do
    rm -rf "${K:?}/$d"
done
# hardware database: only used for input key remaps, not needed to reach the squashfs
rm -f "${DESTDIR}/usr/lib/udev/hwdb.bin" "${DESTDIR}/etc/udev/hwdb.bin"
# store modules uncompressed: the outer xz then compresses them as one stream (smaller)
if command -v xz >/dev/null 2>&1; then
    find "$K" -name '*.ko.xz' -exec xz -d -f {} +
fi
exit 0
EOF
chmod 755 "$C/etc/initramfs-tools/hooks/zz-trilobite-slim"

# ---------------------------------------------------------------- file trim
log "file trim"
# leftovers that existed before the dpkg excludes (minbase) or that excludes can't express
find "$C/usr/share/doc" -mindepth 1 ! -type d ! -name copyright -delete 2>/dev/null || true
find "$C/usr/share/doc" -mindepth 1 -type d -empty -delete 2>/dev/null || true
rm -rf "$C"/usr/share/man/* "$C"/usr/share/info/* "$C"/usr/share/gtk-doc "$C"/usr/share/lintian "$C"/usr/share/linda
find "$C/usr/share/locale" -mindepth 1 -maxdepth 1 -type d ! -name 'en*' -exec rm -rf {} + 2>/dev/null || true
if [ -d "$C/usr/share/help" ]; then
    find "$C/usr/share/help" -mindepth 1 -maxdepth 1 ! -name C -exec rm -rf {} +
fi
# X11 compose/locale data: keep only C and en_US.UTF-8 (+ the index files)
if [ -d "$C/usr/share/X11/locale" ]; then
    find "$C/usr/share/X11/locale" -mindepth 1 -maxdepth 1 -type d ! -name C ! -name en_US.UTF-8 -exec rm -rf {} +
fi
# Qt WebEngine: en-US locale pak only (dpkg excludes also handle future upgrades)
for d in "$C"/usr/share/qt6/translations/qtwebengine_locales "$C"/usr/share/qt6/qtwebengine_locales; do
    [ -d "$d" ] && find "$d" -type f ! -name 'en-US.pak' -delete
done
# Falkon translations except English
for d in "$C"/usr/share/falkon/locale "$C"/usr/share/falkon/translations; do
    [ -d "$d" ] && find "$d" -mindepth 1 -maxdepth 1 ! -name 'en*' -exec rm -rf {} +
done
rm -f "$C/usr/lib/qt6/libexec/webenginedriver"
rm -rf "$C/usr/lib/grub/x86_64-efi/monolithic"
rm -f "$C/usr/share/qt6/resources/qtwebengine_devtools_resources.pak"
# icon caches
for th in "$C"/usr/share/icons/*/; do
    [ -f "$th/index.theme" ] && in_c gtk-update-icon-cache -f -q "/usr/share/icons/$(basename "$th")" 2>/dev/null || true
done

# ---------------------------------------------------------------- initramfs
log "regenerate initramfs"
in_c update-initramfs -u -k all

# ---------------------------------------------------------------- final cleanup
log "final cleanup"
apt_c clean
rm -rf "$C"/var/lib/apt/lists/* "$C"/var/cache/apt/*.bin
find "$C/var/cache" -mindepth 1 -maxdepth 1 ! -name apt ! -name debconf ! -name ldconfig -exec rm -rf {} + 2>/dev/null || true
find "$C/var/cache/apt" -mindepth 1 ! -type d -delete 2>/dev/null || true
find "$C/var/log" -type f -delete 2>/dev/null || true
rm -rf "$C"/tmp/* "$C"/var/tmp/* "$C/root/.bash_history"
rm -f "$C"/var/lib/dpkg/*-old "$C"/var/cache/debconf/*-old
# machine identity must be generated on first boot
: > "$C/etc/machine-id"
rm -f "$C/var/lib/dbus/machine-id"
mkdir -p "$C/var/lib/dbus" && ln -sf /etc/machine-id "$C/var/lib/dbus/machine-id"
# cleanup() removes the build proxy, CA copy and policy-rc.d and unmounts.
log "02-chroot-packages.sh done"
