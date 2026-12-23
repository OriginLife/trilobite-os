---
name: run-trilobite-os
description: Build, run, boot, test and screenshot Trilobite OS. Use when asked to start or boot the OS or its ISO, take a screenshot of the desktop, check a change to the theme, panel, installer or updater in the real system, run a test install, or rebuild the ISO.
---

Trilobite OS is a Debian 13 + Xfce live ISO built by the scripts in `build/`. Drive it with
`.claude/skills/run-trilobite-os/driver.py`, which boots an ISO in QEMU and gives you a root shell,
mouse, keyboard and screenshots. QEMU stays up between calls, so each command is one short call.

All paths are relative to the folder that holds `build/`. Work as root.

## Prerequisites

Ubuntu 24.04. The driver itself needs only Python 3 and QEMU; the rest is for rebuilding the ISO.

```bash
apt-get update
apt-get install -y --no-install-recommends qemu-system-x86 qemu-utils ovmf \
  xorriso squashfs-tools grub-common grub-pc-bin grub-efi-amd64-bin mtools
```

You need a base ISO. If you only have the two halves, join them (SHA-256 of 0.1 starts `040aadcc`):

```bash
cat trilobite-os-0.1-amd64.iso.0.bin trilobite-os-0.1-amd64.iso.1.bin > /tmp/trilobite.iso
sha256sum /tmp/trilobite.iso
```

## Run (agent path)

```bash
export TRILO_ISO=/tmp/trilobite.iso
D=.claude/skills/run-trilobite-os/driver.py

python3 $D boot                    # 2-4 min cold; about 3 s afterwards, from a snapshot
python3 $D ss desktop              # -> /tmp/trilobite-vm/shots/desktop.png  (look at it)

python3 $D click 18 782            # the trilobite start button (screen is 1280x800)
sleep 4
python3 $D type mousepad
sleep 3
python3 $D key enter
python3 $D wait-window mousepad
python3 $D type 'Hello, Cambrian!'
python3 $D ss mousepad

python3 $D sh 'systemctl --failed --no-legend; free -m'             # root shell
python3 $D user 'thunar /usr/share/icons >/dev/null 2>&1 &'         # start an app in the desktop session
python3 $D wait-window icons
python3 $D windows                 # size+x+y, class, title of every window
python3 $D quit
```

| command | what it does |
|---|---|
| `boot [--iso F] [--fresh] [--uefi] [--menu]` | start and wait for the desktop. `--fresh` ignores the snapshot, `--menu` returns at once so you can work the GRUB menu (10 s timeout) |
| `wait-desktop [SECS]` | wait until the wallpaper and panel are drawn |
| `sh [-t SECS] CMD` / `user CMD` | run as root / as the desktop user with its X and D-Bus environment. Passes the exit status through; 120 s limit by default |
| `push FILE...` / `pull GUEST HOST` | copy files in (to `/tmp/`) / out |
| `ss [NAME]` | screenshot |
| `click X Y [right] [--double]`, `move`, `drag X1 Y1 X2 Y2`, `scroll X Y up\|down [N]` | mouse, in screenshot pixels |
| `key ctrl-s`, `type TEXT` | keyboard |
| `windows`, `wait-window TEXT [SECS]` | find windows |
| `boot-disk [--uefi]` | boot what the installer wrote |
| `quit`, `status` | |

For a second VM at the same time, set another `TRILO_VM=/tmp/some-dir`.

## Try a change without rebuilding the ISO (seconds)

Most changes are in `build/assets/trilobite-*/`. Build the packages and install them in the running VM:

```bash
bash build/04-make-debs.sh build/assets /tmp/debs
python3 $D boot
python3 $D push /tmp/debs/trilobite-desktop_*.deb
python3 $D sh 'dpkg -i /tmp/trilobite-desktop_*.deb'
```

Panel and xfconf defaults are read at login, so log in again to see them:
`python3 $D sh 'systemctl restart lightdm'`, then `python3 $D wait-desktop`.

## Rebuild the ISO (about 5 min on 4 cores)

```bash
bash .claude/skills/run-trilobite-os/remaster.sh /tmp/trilobite.iso /tmp/remaster
python3 $D boot --iso /tmp/remaster/out/trilobite-os-dev.iso
```

This unpacks the base ISO, installs the packages built from `build/assets`, and packs it with
`build/03-make-iso.sh`. It works without the Debian archive. It does not pick up changes to
`01-base.sh` or `02-chroot-packages.sh`: those need `build/build-all.sh WORK_DIR` and access to
`deb.debian.org` and `security.debian.org`. That full build takes about 15 minutes on 4 cores.

## Test the installer

The VM has an empty 12 GB disk, `/dev/vda`. From the live desktop:

```bash
python3 $D sh 'systemd-run --unit=inst trilobite-install --auto --disk /dev/vda --user ada --password trilo --yes'
python3 $D sh 'systemctl is-active inst; tail -2 /var/log/trilobite-install.log'    # repeat until "inactive"
python3 $D quit
python3 $D boot-disk
until python3 $D sh 'pgrep -f lightdm-gtk-greeter' >/dev/null 2>&1; do sleep 3; done; sleep 12
python3 $D type trilo
python3 $D key enter
python3 $D wait-desktop
python3 $D ss installed
```

`installation complete` in the log is success. Expect a long wait: the 0.1 installer starts several
processes for every progress line rsync prints, and in the emulator its copy was still at 30% after
9 minutes. With that line (`pct=$(printf ... | grep ...)`) replaced by a bash regex the whole install
took 7 minutes, and that is the run that was booted and logged in to. Tested with BIOS only.

## Gotchas

- **`boot` rolls the virtual disk back.** The snapshot covers `disk.qcow2` too, so a plain `boot`
  after an install wipes the install. Use `boot-disk`.
- **No `/dev/kvm` in a cloud container.** Everything is emulated and much slower than real hardware. Leave 3-5 s between opening something and the screenshot. Falkon needs 30 s or more.
- **The desktop exists before it is drawn.** The panel and `xfdesktop` run for a good 10 s over a
  black screen. `boot` and `wait-desktop` check the pixels; a `pgrep` loop of your own will fool you.
- **The Super key does not open the menu** in 0.1 (nothing binds it). Click 18,782 or run
  `user xfce4-popup-whiskermenu`.
- **No `xdotool`, `wmctrl` or `xprop` in the image.** `windows` asks libX11 through Python instead.
- **The root shell is not part of the image.** The driver passes a systemd unit to the guest through
  SMBIOS credentials (systemd 256+), on the second serial port. Nothing needs patching, and it
  works on the live ISO, a rebuilt ISO and an installed disk.
- **Cal's tour covers the desktop after a first login.** Press `esc` twice before other checks.
- **Start apps that need admin rights from the menu**, not with `user`: polkit only trusts the real login session, so
  Dig Site started by `user` says permission was not given.
- **The guest has no web access** when the host only reaches the internet through a proxy. Falkon
  opens but pages don't load, and the updater can't be tested against its real repository.
- **The squashfs has no kernel in `/boot`.** It sits next to it on the ISO as `live/vmlinuz`.
  `03-make-iso.sh` fails on a plain `unsquashfs` tree until it is put back; `remaster.sh` does that.
- **The icon labels on the desktop flip** between plain and boxed on their own (stock 0.1
  does it too), so it is not a rendering bug in your change.

## Troubleshooting

- **`no window titled ...`**: the app is slow or did not start. Take a screenshot, or start it with
  `user 'APP >/tmp/app.log 2>&1 &'` and read the log with `sh`.
- **`QMP input-send-event: Parameter 'data' does not accept value ...`**: wrong key name. Keys are
  QEMU qcodes: `ret`, `esc`, `tab`, `f1`, `pgdn`, `meta_l`.
- **`no answer from the guest shell`**: the guest is still booting, or an earlier `sh` command is
  still running (they run one at a time). For long jobs use `sh 'systemd-run --unit=NAME CMD'` and poll.
- **`.../chroot exists: use an empty WORK_DIR`** from `remaster.sh`: pass a new folder.
