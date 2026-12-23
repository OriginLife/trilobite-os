# Trilobite OS

A small, fossil-themed Linux desktop built on Debian 13 and Xfce. It runs from a USB stick and installs to a disk.

![Cal's tour of the desktop](docs/tour.png)

- Cal the trilobite shows new users around at the first login. The tour can be skipped.
- Dig Site installs a hand-picked list of 40 Debian apps with a click.
- One-click updates, trash, USB drives, clock sync and Wi-Fi firmware for Intel, Realtek, Atheros, Broadcom and MediaTek.
- Screen lock, Bluetooth, and a battery icon on laptops.
- Works on BIOS and UEFI computers, 64-bit Intel or AMD. Secure Boot can stay on.

![Dig Site](docs/dig-site.png)

It has been tested in an emulator only so far. Try it in a virtual machine first. Installing erases the disk you pick.

## Download

The ISO is on the [Releases page](https://github.com/OriginLife/trilobite-os/releases). Check it before you use it:

| Version | SHA-256 of the ISO |
|---|---|
| 0.2 | `93388fa68fc2c647a947781ab99653df251a3955b86eaa7964856974dcfcef08` |
| 0.1.2 | `5bf3f4537a66c25f9a86cba301e5322501827547272cfcaf5a605d7b871c6a10` |

## Build it

On Ubuntu 24.04 or Debian, as root:

```bash
apt-get install debootstrap debian-archive-keyring squashfs-tools xorriso mtools \
  dosfstools grub-common grub-pc-bin dpkg-dev
bash build/build-all.sh WORK_DIR
```

The ISO ends up in `WORK_DIR/out`. It takes about 15 minutes on 4 cores and downloads from Debian's servers.

Each `build/assets/trilobite-*` folder becomes one Debian package. `build/SPEC.md` describes the layout and
`CHANGES.md` lists what changed. `build/05-publish-apt-repo.sh` signs the packages for the update server.
