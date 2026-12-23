# Trilobite OS changes

## 0.1.2

Added
- Clock sync (systemd-timesyncd).
- Trash in the file manager, and USB drives and discs that mount when plugged in. Nothing on them opens or runs by itself.
- Cal's tour (`trilobite-tutorial`): the first time someone logs in, a cartoon trilobite shows them around with a
  spotlight. It can be skipped, and started again from the menu as Field Guide.

Changed
- The app store is now called Dig Site. The package and command are still `trilobite-store`, so updates carry on.

- New signing key for Trilobite's own updates, D9CA 946B 2FF2 F655 902D 9114 FBE7 7F63 8469 BB54. The first one was
  lost, so copies of 0.1 and 0.1.1 have to be reinstalled to get Trilobite updates.

Fixed
- Store: removed Telegram, which Debian 13 doesn't have. The other 40 apps were checked against Debian's package list.
- Installer: the disk being installed to is hidden from the automounter until the install ends.

Build
- First ISO made by a clean `build-all.sh` run instead of by updating the previous image.

## 0.1.1

Added
- Trilobite Store (`trilobite-store`): 41 picked Debian apps, install or remove with a click. The app list is
  `/usr/share/trilobite-store/catalog`; the root helper accepts nothing that isn't in it.
- Compressed swap in RAM (`trilobite-tuning`) on live and installed systems, sized at half the memory, 4 GiB at most.
- The Super key and Alt+F1 open the trilobite menu.

Fixed
- Boot menu: "Boot from first hard disk" restarted the USB stick on BIOS computers. It now starts the internal disk.
- Updater: closing the progress window could stop an update in the middle of installing packages.
- Installer: progress reporting started several processes per line of output and held up the copy.
- Menu: removed "Mail Reader" (no mail app is installed) and yad's "Icon Browser".
- Desktop icon labels sometimes turned into dark text on a pale box. They stay white on the wallpaper now.

Smaller
- Removed 21 superseded Intel Wi-Fi firmware files and one unused AMD camera blob (36.6 MB before compression).
  Every Intel chip keeps the newest version its driver can load.

Build
- `build-all.sh` checks for its tools first; version numbers come from `os-release`; Debian's signing key is required.

Known gaps
- `https://originlife.github.io/trilobite-apt/` has to exist before Trilobite's own updates can arrive.
- (Clock sync, trash and USB automount arrived in 0.1.2.) No Bluetooth, screen lock or CPU microcode yet: these need packages from Debian.
- Wi-Fi, volume, battery and file-type icons are still the stock ones.
